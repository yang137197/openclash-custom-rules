"""Isolated native-core regression: localhost fixtures, no router or subscriptions."""
import argparse
import copy
import hashlib
import http.client
import http.server
import json
import select
import socket
import socketserver
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

from build_dual_subscription import ROOT, PROFILE, VERSION, FIRST, EXIT, MEDIA, DEFAULT, SERVICES
from strict_yaml import load_yaml
from build_russia_routing import RUSSIA, RU_PROVIDER, IK_PROVIDER_FILTER, RU_FIXTURE_SHA
from build_cn_direct import CN_RULE
from build_ikuuu_dns import NODE_POLICY, PLACEHOLDERS
import build_inherited_dns as inherited_dns
import verify_inherited_dns
import build_media_provider as media
import build_flybit_manual as flybit
import build_flybit_pair as pair

URLLIB = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def field(number, value):
    def varint(n):
        result = bytearray()
        while n > 127:
            result.append((n & 127) | 128)
            n >>= 7
        result.append(n)
        return bytes(result)
    return varint(number * 8 + 2) + varint(len(value)) + value


def geosite(code, domains):
    return field(1, field(1, code.encode()) + b"".join(field(2, b"\x08\x02" + field(2, d.encode())) for d in domains))


def exact(stream, size):
    value = stream.read(size)
    if len(value) != size:
        raise OSError("short fixture request")
    return value


class TCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    # A provider launches many probes at once; Python's default backlog of five
    # is smaller than this fixture and can turn local saturation into a failure.
    request_queue_size = 128


TRAIL = []


class Proxy(socketserver.StreamRequestHandler):
    def handle(self):
        self.connection.settimeout(3)
        try:
            if self.server.kind == "http":
                line = self.rfile.readline().decode().strip()
                while self.rfile.readline() not in (b"\r\n", b"\n", b""):
                    pass
                if not line.startswith("CONNECT ") or not self.server.alive:
                    self.wfile.write(b"HTTP/1.1 502 Failed\r\nContent-Length: 0\r\n\r\n")
                    return
                host, port = line.split()[1].rsplit(":", 1)
                time.sleep(self.server.delay)
                ok = b"HTTP/1.1 200 Connection established\r\n\r\n"
            else:
                version, count = exact(self.rfile, 2)
                methods = exact(self.rfile, count)
                method = 2 if 2 in methods else 0
                self.wfile.write(bytes((5, method)))
                self.wfile.flush()
                if method == 2:
                    exact(self.rfile, 1)
                    exact(self.rfile, exact(self.rfile, 1)[0])
                    exact(self.rfile, exact(self.rfile, 1)[0])
                    self.wfile.write(b"\x01\x00")
                    self.wfile.flush()
                version, command, reserved, address_type = exact(self.rfile, 4)
                if command != 1:
                    return
                host = (socket.inet_ntoa(exact(self.rfile, 4)) if address_type == 1 else
                        exact(self.rfile, exact(self.rfile, 1)[0]).decode())
                port = int.from_bytes(exact(self.rfile, 2), "big")
                ok = b"\x05\x00\x00\x01\x7f\x00\x00\x01\x00\x00"
            # Every connection in this harness stays on the local computer.
            if int(port) not in self.server.allowed_ports:
                return
            with socket.create_connection(("127.0.0.1", int(port)), timeout=2) as upstream:
                TRAIL.append((self.server.label, host, int(port)))
                self.wfile.write(ok)
                self.wfile.flush()
                sockets = (self.connection, upstream)
                while True:
                    ready, _, _ = select.select(sockets, [], [], 3)
                    if not ready:
                        return
                    for source in ready:
                        data = source.recv(65536)
                        if not data:
                            return
                        (upstream if source is self.connection else self.connection).sendall(data)
        except (OSError, ValueError):
            return


class Origin(http.server.BaseHTTPRequestHandler):
    def do_HEAD(self):
        self.send_response(204)
        self.end_headers()

    def do_GET(self):
        body = b"local-fixture-ok"
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class HTTPServer(http.server.ThreadingHTTPServer):
    request_queue_size = 128


NODE_ZONE = "ik-fixture.test"


class DNS(socketserver.BaseRequestHandler):
    def answer(self, packet, private=False):
        end = 12
        labels = []
        while packet[end]:
            labels.append(packet[end + 1:end + 1 + packet[end]].decode("ascii"))
            end += packet[end] + 1
        host = ".".join(labels).lower()
        end += 5
        question = packet[12:end]
        is_a = packet[end - 4:end - 2] == b"\x00\x01"
        if is_a:
            self.server.queries.add(host)
            # The ordinary resolver cannot return any IP for an iKuuu entry.
            # The dedicated TCP resolver cannot answer unrelated queries.
            in_zone = host == NODE_ZONE or host.endswith("." + NODE_ZONE)
            is_a = private == in_zone
        header = packet[:2] + b"\x81\x80\x00\x01" + (b"\x00\x01" if is_a else b"\x00\x00") + b"\x00\x00\x00\x00"
        answer = b"\xc0\x0c\x00\x01\x00\x01\x00\x00\x00\x01\x00\x04\x7f\x00\x00\x01" if is_a else b""
        return header + question + answer

    def handle(self):
        packet, sock = self.request
        sock.sendto(self.answer(packet), self.client_address)


class NodeDNS(DNS):
    def handle(self):
        self.request.settimeout(3)
        try:
            with self.request.makefile("rb") as stream:
                while True:
                    size = int.from_bytes(exact(stream, 2), "big")
                    response = self.answer(exact(stream, size), private=True)
                    self.request.sendall(len(response).to_bytes(2, "big") + response)
        except OSError:
            return


def start(server):
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def free_port():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return listener.getsockname()[1]


def official_merge(ruby, library, base, modules, output):
    code = ("require 'yaml'; require ARGV.shift; value=YAML.load_file(ARGV.shift); "
            "ARGV.each {|p| value=YAML.overwrite(value,YAML.load(File.read(p).split('[YAML]',2).last))}; "
            "STDOUT.write(YAML.dump(value))")
    result = subprocess.run([ruby, "-EUTF-8:UTF-8", "-e", code, str(library), str(base), *map(str, modules)],
                            capture_output=True, check=True)
    output.write_bytes(result.stdout)
    return yaml.safe_load(result.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", required=True)
    parser.add_argument("--ruby", required=True)
    parser.add_argument("--official-yaml", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--version", default=VERSION, help="Catalog version to validate; defaults to the released baseline")
    parser.add_argument("--russia-rules", type=Path, help="Pinned real category-ru.mrs for Russia routing tests")
    args = parser.parse_args()
    version = args.version
    version_directory = ROOT / "profiles" / PROFILE / "versions" / f"v{version}"
    assert hashlib.sha256(args.official_yaml.read_bytes()).hexdigest() == "1249abf411e1df9e8fe542fb3584f34a27e6e3a587942e5d9f759a32b1bd8261"
    cases = []
    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        cases.append(name)
    servers = []
    process = None
    with tempfile.TemporaryDirectory(prefix="dual-jp-native-") as directory:
        home = Path(directory)
        try:
            origin = start(HTTPServer(("127.0.0.1", 0), Origin))
            servers.append(origin)
            origin_port = origin.server_port
            def proxy(label, delay=0.01, kind="http"):
                server = TCPServer(("127.0.0.1", 0), Proxy)
                server.kind, server.label, server.delay, server.alive = kind, label, delay, True
                server.allowed_ports = {origin_port}
                servers.append(start(server))
                return server
            jp_fast, jp_slow = proxy("IK-fast", .01), proxy("IK-slow", .12)
            a, b, c = proxy("A", .15), proxy("B", .03), proxy("C", .005)
            isp = proxy("ISP", kind="socks")
            for server in (jp_fast, jp_slow):
                server.allowed_ports.add(isp.server_address[1])
            catalog = json.loads((ROOT / "profiles/catalog.json").read_text(encoding="utf-8"))
            current_profile = catalog["profiles"][PROFILE]
            if version not in current_profile["versions"]:
                raise ValueError("requested version is not recorded in the catalog")
            cloud_path = (ROOT / current_profile["latestModulePath"] if current_profile["currentVersion"] == version
                          else version_directory / "openclash-overwrite.conf")
            cloud = load_yaml(cloud_path.read_text(encoding="utf-8"), module=True)
            entry = current_profile["versions"][version]
            media_config = {media.VERSION: media, flybit.VERSION: flybit, pair.VERSION: pair}.get(version)
            manual = media_config in (flybit, pair)
            media_provider = pair.PROVIDER if media_config is pair else media.PROVIDER
            media_name = media_config.GROUP if media_config else MEDIA
            local_text = (ROOT / entry["localModuleTemplatePath"]).read_text(encoding="utf-8")
            policy_type = entry.get("nodeDnsPolicy")
            inherit = media_config is not None or version == inherited_dns.VERSION
            private_dns = inherit or policy_type == "router-local-ikuuu"
            if inherit:
                local = inherited_dns.load_local(local_text)
                if media_config:
                    media_config.validate_scope(cloud, local)
                else:
                    inherited_dns.validate_scope(cloud, local)
                check("only-approved-local-dns-action", policy_type == inherited_dns.POLICY)
            else:
                local = load_yaml(local_text, module=True)
            if private_dns:
                if not inherit:
                    check("public-template-only-has-dns-placeholders", local["dns"] == {NODE_POLICY + "!": PLACEHOLDERS})
                node_dns = TCPServer(("127.0.0.1", 0), NodeDNS)
                node_dns.queries = set()
                servers.append(start(node_dns))
                node_policy = {"+." + NODE_ZONE: f"tcp://resolver.example.test:{node_dns.server_address[1]}"}
                if not inherit:
                    local["dns"][NODE_POLICY + "!"] = node_policy
            ordered_ikuuu = cloud["proxy-groups!"][0]["type"] == "fallback"
            russia_enabled = any(g["name"] == RUSSIA for g in cloud["proxy-groups!"])
            cn_suffix_direct = CN_RULE in cloud["rules!"]
            if russia_enabled:
                assert args.russia_rules and hashlib.sha256(args.russia_rules.read_bytes()).hexdigest() == RU_FIXTURE_SHA
                ru_a, ru_b = proxy("RU-A", .15), proxy("RU-B", .005)
            base = dict(**{"mixed-port": free_port(), "allow-lan": False, "mode": "rule",
                           "external-controller": "127.0.0.1:" + str(free_port()),
                           "proxy-groups": [{"name": "美国", "type": "select", "proxies": ["DIRECT"]}],
                           "sentinel": {"keep": ["plugin-base", 1]}})
            base_path, local_path = home / "base.yaml", home / "local.conf"
            base_path.write_text(yaml.safe_dump(base), encoding="utf-8")
            local["proxies+"][0].update(server="127.0.0.1", port=isp.server_address[1], username="fixture", password="fixture")
            # Fill only placeholders for the real merge. Provider input remains
            # HTTP at this stage; synthetic files are substituted afterwards.
            for key, pd in local["proxy-providers"].items():
                pd["url"] = "http://127.0.0.1:1/local-fixture-only/" + key
            if inherit:
                merged = verify_inherited_dns.verify(args, home, base, local, cloud_path,
                                                     node_policy, check, official_merge, media_config=media_config)
            else:
                local_path.write_text("[YAML]\n" + yaml.safe_dump(local, allow_unicode=True, sort_keys=False), encoding="utf-8")
                merged = official_merge(args.ruby, args.official_yaml, base_path,
                                        [local_path, cloud_path], home / "merged.yaml")
            check("official-merge-replaces-groups-keeps-plugin-base", merged["sentinel"] == base["sentinel"] and
                  [g["name"] for g in merged["proxy-groups"]] == [g["name"] for g in cloud["proxy-groups!"]])
            if russia_enabled:
                provider = merged["proxy-providers"]["dual-ikuuu"]
                original = local["proxy-providers"]["dual-ikuuu"]
                check("official-merge-widens-only-ikuuu-provider-filter", provider["filter"] == IK_PROVIDER_FILTER and
                      {k: v for k, v in provider.items() if k != "filter"} == {k: v for k, v in original.items() if k != "filter"})
            check("official-merge-retains-entire-selected-direct-payload", merged["rule-providers"]["Manual-Direct"]["payload"] ==
                  cloud["rule-providers"]["Manual-Direct"]["payload"])
            if cn_suffix_direct:
                check("official-merge-keeps-cn-rule-before-business-routing", merged["rules"].count(CN_RULE) == 1 and
                      merged["rules"].index(CN_RULE) + 1 == merged["rules"].index("GEOSITE,tiktok," + EXIT))
            check("official-merge-consumes-nested-dns-operators", "nameserver-policy" in merged["dns"] and
                  not any(key.endswith(("!", "+", "-", "*")) for key in merged["dns"]))
            if private_dns and not inherit:
                check("official-merge-preserves-only-local-node-policy", merged["dns"].get(NODE_POLICY) == node_policy)
                # Also exercise plugin defaults and a provider's ordinary DNS policy.
                base["dns"] = {NODE_POLICY: {"+.stale.test": "127.0.0.1"}, "nameserver-policy": node_policy}
                base_path.write_text(yaml.safe_dump(base), encoding="utf-8")
                clean = official_merge(args.ruby, args.official_yaml, base_path, [local_path, cloud_path],
                                       home / "with-plugin-dns.yaml")
                check("official-merge-removes-stale-node-policy-and-keeps-business-dns", clean == merged)
                old_cloud = version_directory.parent / "v1.0.11" / "openclash-overwrite.conf"
                old = official_merge(args.ruby, args.official_yaml, base_path, [local_path, old_cloud],
                                     home / "old-cloud.yaml")
                check("previous-cloud-reproduces-node-policy-loss", old["dns"][NODE_POLICY] == {})
                old["dns"][NODE_POLICY] = node_policy
                old["rule-providers"]["Manual-Direct"]["payload"] = merged["rule-providers"]["Manual-Direct"]["payload"]
                check("only-node-dns-diff-after-merge-with-same-manual-payload", old == merged)
            def node(name, server):
                return dict(name=name, type="http", server="127.0.0.1", port=server.server_address[1])
            # The fastest node is deliberately last, so choosing the first
            # unknown node cannot masquerade as minimum-delay selection.
            ik_nodes = [node(f"🇯🇵 日本Z{n:02d} | IEPL", jp_fast if n == 12 else jp_slow) for n in range(1, 13)]
            ik_nodes += [node("🇺🇸 美国Z01 | IEPL", jp_fast), node("日本专线01|BGP|流媒体", jp_fast)]
            if russia_enabled:
                ik_nodes += [node("🇷🇺 俄罗斯Z01 | IEPL", ru_a), node("RU02 | IEPL", ru_b), node("Россия 03", ru_b),
                             node("Peru 01", jp_fast), node("Brunei 02", jp_fast)]
            media_nodes = [node(f"🇯🇵日本高速{n:02d}|BGP|CUCM", c) for n in range(6, 0, -1)]
            media_nodes += [node(f"🇯🇵日本专线{n:02d}|BGP|流媒体", a if n == 1 else b) for n in range(5, 0, -1)]
            media_nodes += [node("新加坡专线01|BGP|流媒体", c), node("日本Z01 | IEPL", c), node("日本专线100|BGP|流媒体", c)]
            if media_config is pair:
                # None of these names match the old Japanese media filter.
                media_nodes = [node("🇸🇬 SG-01", c), node("日本Z01 | IEPL", b),
                             node("Madrid", a), node("测试 04", c)]
                check("flybit-only-paired-provider-keys",
                      set(merged["proxy-providers"]) == {"dual-ikuuu", "dual-flybit"})
                check("paired-provider-preserves-url-and-health",
                      merged["proxy-providers"][media_provider] == local["proxy-providers"][media_provider])
            if private_dns:
                ik_nodes[0]["server"] = "jp.entry." + NODE_ZONE
                ru_node = next(n for n in ik_nodes if "俄罗斯Z01" in n["name"])
                media_node = next(n for n in media_nodes if n["port"] == a.server_address[1])
                ru_node["server"] = "ru.entry." + NODE_ZONE
                media_node["server"] = NODE_ZONE + ".other.test"
            test_url = f"http://127.0.0.1:{origin_port}/generate_204"
            for key, nodes in (("dual-ikuuu", ik_nodes), (media_provider, media_nodes)):
                fixture_path = home / (key + ".yaml")
                fixture_path.write_text(yaml.safe_dump({"proxies": nodes}, allow_unicode=True), encoding="utf-8")
                pd = merged["proxy-providers"][key]
                pd["type"], pd["path"] = "file", str(fixture_path)
                pd.pop("url")
                pd["health-check"].update(url=test_url, interval=3600)
            for g in merged["proxy-groups"]:
                g.update(url=test_url, interval=3600)
            service_domains = {s: f"{s}.example.test" for s in SERVICES}
            if russia_enabled:
                service_domains["telegram"] = "telegram.org"
            for name, pd in merged["rule-providers"].items():
                if pd["type"] != "http":
                    continue
                if russia_enabled and name == RU_PROVIDER:
                    fixture_path = home / "category-ru.mrs"
                    fixture_path.write_bytes(args.russia_rules.read_bytes())
                    pd.update(type="file", path=str(fixture_path))
                    pd.pop("url")
                    continue
                fixture_path = home / (name + ".yaml")
                domains = [service_domains[name[5:]]] if name.startswith("dual-") else ["china.example.test", "china.example.ru"]
                if russia_enabled and name == "dual-telegram":
                    domains.append("t.me")
                if cn_suffix_direct and name == "dual-youtube":
                    domains.append("media-collision.example.cn")
                fixture_path.write_text(yaml.safe_dump({"payload": domains}), encoding="utf-8")
                pd.update(type="file", format="yaml", path=str(fixture_path))
                pd.pop("url")
            (home / "geosite.dat").write_bytes(
                geosite("tiktok", ["tiktok.example.test"] + (["tiktok-collision.example.cn"] if cn_suffix_direct else [])) +
                geosite("google", ["google.example.test"] + (["google-collision.example.cn"] if cn_suffix_direct else [])) +
                geosite("private", ["lan"]) + geosite("cn", ["china.example.test"]))
            if cn_suffix_direct:
                merged["rule-providers"]["ru-critical"]["payload"].append("+.russia-collision.example.cn")
            # Non-matching CIDRs avoid external geodata downloads while retaining
            # actual GEOIP-rule parsing in the native core.
            geo = b"".join(field(1, field(1, code.encode()) + field(2, field(1, bytes(ip)) + b"\x10\x20"))
                           for code, ip in (("CN", (192, 0, 2, 1)), ("telegram", (192, 0, 2, 2)), ("private", (192, 0, 2, 3))))
            (home / "geoip.dat").write_bytes(geo)
            merged["geodata-mode"] = True
            merged["geo-auto-update"] = False
            merged["geox-url"] = {"geosite": "http://127.0.0.1:1/no-external-geodata", "geoip": "http://127.0.0.1:1/no-external-geodata"}
            dns_server = start(socketserver.ThreadingUDPServer(("127.0.0.1", 0), DNS))
            dns_server.queries = set()
            servers.append(dns_server)
            dns_address = "127.0.0.1:" + str(dns_server.server_address[1])
            # Resolve only after rule matching: static hosts would turn every
            # fixture destination into a private IP before the real rules run.
            runtime_dns = merged["dns"]
            merged["dns"] = {"enable": True, "listen": "127.0.0.1:" + str(free_port()),
                             "nameserver": [dns_address], "default-nameserver": [dns_address],
                             "proxy-server-nameserver": [dns_address], "enhanced-mode": "redir-host"}
            if private_dns:
                merged["dns"][NODE_POLICY] = runtime_dns[NODE_POLICY]
                merged["dns"]["respect-rules"] = runtime_dns["respect-rules"]
            # Real source equality was checked immediately after the official
            # merge. Use synthetic data for routing so daily edits (including
            # an empty list) never have to preserve any particular user domain.
            merged["rule-providers"]["Manual-Direct"]["payload"] = ["DOMAIN,manual.example.test", "DOMAIN,manual.example.ru"]
            config_path = home / "config.yaml"
            config_path.write_text(yaml.safe_dump(merged, allow_unicode=True, sort_keys=False, width=100000), encoding="utf-8")
            tested = subprocess.run([args.core, "-t", "-d", str(home), "-f", str(config_path)], capture_output=True)
            if tested.returncode:
                raise AssertionError(tested.stdout.decode("utf-8", errors="replace") + tested.stderr.decode("utf-8", errors="replace"))
            check("native-core-parses-all-real-logical-rules-and-groups", True)
            core_log = (home / "core.txt").open("w", encoding="utf-8")
            process = subprocess.Popen([args.core, "-d", str(home), "-f", str(config_path)], stdout=core_log, stderr=subprocess.STDOUT)
            endpoint = "http://" + merged["external-controller"]
            def api(path):
                with URLLIB.open(endpoint + path, timeout=8) as response:
                    return json.loads(response.read() or b"{}")
            def wait_for(fn, seconds=15):
                deadline = time.monotonic() + seconds
                while time.monotonic() < deadline:
                    try:
                        if fn():
                            return True
                    except (OSError, ValueError):
                        pass
                    time.sleep(.2)
                return False
            def group(name):
                return api("/proxies/" + urllib.parse.quote(name, safe=""))
            check("native-core-starts", wait_for(lambda: "proxies" in api("/proxies")))
            expected = [f"LXY: 🇯🇵日本专线{n:02d}|BGP|流媒体" for n in range(1, 6)] + [f"LXY: 🇯🇵日本高速{n:02d}|BGP|CUCM" for n in range(1, 7)]
            if manual:
                expected = ["REJECT"] + [media_config.PREFIX + n["name"] for n in media_nodes]
                check("manual-group-only-second-feed-in-original-order", group(media_name)["all"] == expected)
                check("manual-group-selector-starts-rejected", group(media_name)["type"] == "Selector"
                      and group(media_name)["now"] == "REJECT")
            else:
                if media_config:
                    expected = [media.PREFIX + n.removeprefix("LXY: ") for n in expected]
                    expected += [media.PREFIX + node["name"] for node in media_nodes[-3:]]
                check("subscription-shuffle-and-added-numbers-preserve-priority", group(media_name)["all"] == expected)
            check("supplier-isolation-and-new-ikuuu-Z12-in-both-groups", group(FIRST)["all"] == group(DEFAULT)["all"] and len(group(FIRST)["all"]) == 12 and all("日本Z" in n for n in group(FIRST)["all"]))
            check("isp-group-only-fixed-local-exit", group(EXIT)["all"] == ["TikTok-ISP-Local"])
            if russia_enabled:
                expected_ru = ["IK: 🇷🇺 俄罗斯Z01 | IEPL", "IK: RU02 | IEPL", "IK: Россия 03"]
                check("russia-only-ikuuu-russian-nodes-in-provider-order", group(RUSSIA)["all"] == expected_ru)
            def refresh(provider=media_provider):
                def history():
                    entry = api("/providers/proxies/" + provider)["proxies"][0]
                    return entry.get("extra", {}).get(test_url, {}).get("history", entry.get("history"))
                previous = history()
                # Native health checks share a one-second singleDo cache.
                time.sleep(1.1)
                api("/providers/proxies/" + provider + "/healthcheck")
                if not wait_for(lambda: history() != previous, 8):
                    raise AssertionError("provider health refresh produced no new history")
                time.sleep(.2)
            if manual:
                def select_media(name):
                    req = urllib.request.Request(
                        endpoint + "/proxies/" + urllib.parse.quote(media_name, safe=""),
                        data=json.dumps({"name": name}).encode(), method="PUT",
                        headers={"Content-Type": "application/json"})
                    with URLLIB.open(req, timeout=5) as response:
                        assert response.status == 204

                selected_a = media_config.PREFIX + media_node["name"]
                select_media(selected_a)
                refresh()
                check("manual-choice-survives-health-refresh", group(media_name)["now"] == selected_a)
                a.alive = False
                refresh()
                def selected_health():
                    nodes = api("/providers/proxies/" + media_provider)["proxies"]
                    chosen = next(n for n in nodes if n["name"] == selected_a)
                    return chosen["extra"][test_url]["alive"]
                check("manual-choice-measured-down", selected_health() is False)
                check("manual-no-failover-when-down", group(media_name)["now"] == selected_a)
                select_media(expected[1])
                check("manual-user-can-switch", group(media_name)["now"] == expected[1])
                a.alive = True
                refresh()
                check("manual-recovery-does-not-preempt", selected_health() is True
                      and group(media_name)["now"] == expected[1])
                select_media(selected_a)
            else:
                refresh()
                check("all-healthy-uses-A-not-latency-ranking", group(media_name)["now"] == expected[0])
                a.alive = False
                refresh()
                check("A-failed-uses-B", wait_for(lambda: group(media_name)["now"] == expected[1], 8))
                b.alive = False
                refresh()
                check("all-dedicated-failed-uses-first-highspeed", group(media_name)["now"] == expected[5])
                b.alive = True
                refresh()
                check("B-recovers-preempts-highspeed", group(media_name)["now"] == expected[1])
                a.alive = True
                refresh()
                check("A-recovers-preempts-B", group(media_name)["now"] == expected[0])
            fast_name = "IK: 🇯🇵 日本Z12 | IEPL"
            if ordered_ikuuu:
                first_name = "IK: 🇯🇵 日本Z01 | IEPL"
                def both_choose(name):
                    return wait_for(lambda: group(FIRST)["now"] == name and group(DEFAULT)["now"] == name, 8)
                refresh("dual-ikuuu")
                check("ikuuu-healthy-priority-node-stays-despite-faster-alternative", both_choose(first_name))
                jp_fast.delay = .001
                refresh("dual-ikuuu")
                check("ikuuu-latency-improvement-does-not-switch-either-group", both_choose(first_name))
                jp_slow.alive = False
                refresh("dual-ikuuu")
                check("ikuuu-failed-priority-nodes-fail-over-in-both-groups", both_choose(fast_name))
                before_recovery = len(TRAIL)
                # Exercise the actual chain while the original first hop is down.
                request = urllib.request.Request(endpoint + "/proxies/" + urllib.parse.quote("TikTok-ISP-Local", safe="") +
                    "/delay?" + urllib.parse.urlencode(dict(url=test_url, timeout=5000, **{"expected": "204"})))
                with URLLIB.open(request, timeout=8) as response:
                    check("fixed-ISP-probe-succeeds-after-first-hop-failover", "delay" in json.loads(response.read()))
                check("ISP-probe-uses-failover-first-hop", any(label == "IK-fast" and port == isp.server_address[1]
                      for label, _, port in TRAIL[before_recovery:]))
                jp_slow.alive = True
                refresh("dual-ikuuu")
                check("ikuuu-recovered-priority-node-preempts-in-both-groups", both_choose(first_name))
                selected_ik_label = "IK-slow"
            else:
                check("ikuuu-both-groups-select-lowest-delay", wait_for(lambda: group(FIRST)["now"] == fast_name and group(DEFAULT)["now"] == fast_name, 20))
                selected_ik_label = "IK-fast"
            def route(host):
                before = len(TRAIL)
                connection = http.client.HTTPConnection("127.0.0.1", merged["mixed-port"], timeout=5)
                try:
                    connection.request("GET", f"http://{host}:{origin_port}/sample", headers={"Connection": "close"})
                    response = connection.getresponse()
                    body = response.read()
                finally:
                    connection.close()
                assert response.status == 200 and body == b"local-fixture-ok", host
                return [entry[0] for entry in TRAIL[before:] if entry[2] == origin_port]
            for service, host in service_domains.items():
                check("route-media-" + service, route(host) == ["A"])
            for host in ("claude.ai", "github.com", "google.example.test"):
                check("route-default-" + host, route(host) == [selected_ik_label])
            check("route-dedicated-github-download", route("objects.githubusercontent.com") == ["A"])
            check("manual-direct-remains-direct", route("manual.example.test") == [])
            check("china-domain-remains-direct", route("china.example.test") == [])
            if cn_suffix_direct:
                for host in ("unlisted.example.cn", "deep.sub.example.cn", "example.com.cn", "example.net.cn",
                             "xn--fsqu00a.cn", "Mixed.Example.CN", "root.example.cn.", "foreign-hosted.example.cn",
                             "media-collision.example.cn", "google-collision.example.cn", "russia-collision.example.cn",
                             "tiktok-collision.example.cn"):
                    check("cn-suffix-direct-without-cn-list-" + host, route(host) == [])
                for host in ("example.cn.evil.example", "contains-cn.example", "cnn.com"):
                    check("cn-suffix-boundary-default-" + host, route(host) == [selected_ik_label])
            if russia_enabled:
                refresh("dual-ikuuu")
                check("russia-healthy-first-node-wins-over-faster-node", group(RUSSIA)["now"] == expected_ru[0])
                for host in ("www.ozon.ru", "seller.ozon.com", "cdn.ozonusercontent.com", "api.vk.com", "sun9.userapi.com",
                             "yandex.com", "mail.ru", "wildberries.ru", "avito.ru", "gosuslugi.ru", "rutube.ru",
                             "example.xn--p1ai", "example.su"):
                    check("route-real-russia-list-" + host, route(host) == ["RU-A"])
                for host in ("vk.com.evil.example", "ozon.com.evil.example", "ru.evil.example"):
                    check("russia-domain-boundary-" + host, route(host) == [selected_ik_label])
                check("russia-list-does-not-capture-existing-telegram-media-route", route("t.me") == ["A"])
                check("manual-direct-precedes-russia", route("manual.example.ru") == [])
                check("china-domain-precedes-russia", route("china.example.ru") == [])
                ru_a.alive = False
                refresh("dual-ikuuu")
                check("russia-failed-first-node-fails-over", group(RUSSIA)["now"] == expected_ru[1] and route("seller.ozon.com") == ["RU-B"])
                ru_a.alive = True
                refresh("dual-ikuuu")
                check("russia-recovered-first-node-preempts", group(RUSSIA)["now"] == expected_ru[0] and route("api.vk.com") == ["RU-A"])
                ru_a.alive = ru_b.alive = False
                refresh("dual-ikuuu")
                before_failure = len(TRAIL)
                try:
                    route("seller.ozon.com")
                except (OSError, AssertionError, http.client.HTTPException):
                    failed = True
                else:
                    failed = False
                check("all-russian-nodes-failed-never-falls-back-to-japan-media-or-direct", failed and not any(
                      host == "seller.ozon.com" and port == origin_port for _, host, port in TRAIL[before_failure:]))
                ru_a.alive = ru_b.alive = True
                refresh("dual-ikuuu")
            before = len(TRAIL)
            check("tiktok-full-chain-includes-fixed-ISP", route("tiktok.example.test") == ["ISP"])
            check("tiktok-ISP-connection-actually-traverses-selected-first-hop",
                  any(label == selected_ik_label and port == isp.server_address[1] for label, _, port in TRAIL[before:]))
            if private_dns:
                dedicated = {"jp.entry." + NODE_ZONE, "ru.entry." + NODE_ZONE}
                check("jp-and-ru-use-dedicated-tcp-dns-only", node_dns.queries == dedicated and
                      not dedicated.intersection(dns_server.queries))
                check("node-resolver-host-bootstraps-locally", "resolver.example.test" in dns_server.queries)
                check("unrelated-media-node-uses-default-dns", NODE_ZONE + ".other.test" in dns_server.queries)
            report = dict(profileId=PROFILE, candidateVersion=version, passed=True, caseCount=len(cases), cases=cases,
                          coreVersion=subprocess.check_output([args.core, "-v"], text=True).splitlines()[0],
                          officialMergeSource="vernesong/OpenClash@e553e82", fixturesOnly=True,
                          routerAccess=False, realSubscriptionsUsed=False, formalAcceptance=False)
            if russia_enabled:
                report["russiaRulesFixtureSha256"] = RU_FIXTURE_SHA
            args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(report))
        except Exception:
            if process and process.poll() is None:
                if ordered_ikuuu:
                    ik_state = api("/providers/proxies/dual-ikuuu")
                    print(json.dumps({"firstHop": group(FIRST), "defaultGroup": group(DEFAULT),
                        "ikuuuHealth": [{"name": n["name"], "state": n.get("extra", {}).get(test_url, {})}
                                        for n in ik_state["proxies"]]}))
                state = api("/providers/proxies/" + media_provider)
                print(json.dumps({"providerDiagnostic": {k: v for k, v in state.items() if k != "proxies"},
                                  "sampleNode": state["proxies"][0]}))
                core_log.flush()
                print((home / "core.txt").read_text(encoding="utf-8")[-3500:])
            raise
        finally:
            if process:
                process.terminate()
                process.wait(timeout=10)
                core_log.close()
            for server in servers:
                server.shutdown()
                server.server_close()


if __name__ == "__main__":
    main()
