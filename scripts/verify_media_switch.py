"""Switch only the second subscription URL on a shared, isolated Mihomo home."""
import argparse
import copy
import hashlib
import http.client
import json
from pathlib import Path
import socketserver
import subprocess
import tempfile
import time
import urllib.parse
import urllib.request

import yaml

import build_media_provider as media
import build_flybit_manual as flybit
import build_flybit_pair as pair
from build_inherited_dns import CLOUD, LOCAL, load_local
from verify_dual_subscription_native import (HTTPServer, Origin, Proxy, TCPServer, TRAIL,
                                             URLLIB, free_port, start)
from verify_inherited_dns import merge


class Subscription(Origin):
    def do_GET(self):
        if self.path.startswith("/feed?"):
            self.server.downloads.append(self.path)
            body = yaml.safe_dump({"proxies": self.server.feeds[self.path]},
                                  allow_unicode=True).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            super().do_GET()


def exercise_manual(check, target, port, origin, httpd, path, nodes, proxies, provider_name):
    """Prove the selector blocks before user input and after node deletion."""
    def state():
        with URLLIB.open(target, timeout=3) as response:
            return json.loads(response.read())

    def put(url, payload=None):
        request = urllib.request.Request(url, method="PUT", headers={"Content-Type": "application/json"},
                                         data=json.dumps(payload).encode() if payload else None)
        with URLLIB.open(request, timeout=8) as response:
            assert response.status in (200, 204)

    def sample(case, proxy=None):
        before = len(TRAIL)
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=4)
        body = None
        try:
            connection.request("GET", origin + "/sample", headers={"Connection": "close"})
            body = connection.getresponse().read()
        except (OSError, http.client.HTTPException):
            if proxy:
                raise
        finally:
            connection.close()
        labels = [entry[0] for entry in TRAIL[before:] if entry[2] == httpd.server_port]
        if proxy:
            check(case, body == b"local-fixture-ok" and labels == [proxy])
        else:
            check(case, body != b"local-fixture-ok" and not labels)

    check("native-manual-selector", state()["type"] == "Selector")
    sample("first-start-rejects-before-selection")
    put(target, {"name": nodes[2]})
    sample("user-picked-second-node", "B2")
    proxies["B2"].alive = False
    sample("no-traffic-through-alternate-on-error")
    check("no-automatic-switch", state()["now"] == nodes[2])
    proxies["B2"].alive = True
    sample("recovered-choice-still-used", "B2")
    # Keep the same URL. Only the selected name disappears in this refresh.
    httpd.feeds[path].pop(1)
    provider_url = target.split("/proxies/")[0] + "/providers/proxies/" + provider_name
    put(provider_url)
    deadline = time.monotonic() + 6
    while time.monotonic() < deadline and nodes[2] in state()["all"]:
        time.sleep(.1)
    current = state()
    check("removed-node-returns-to-reject", current["now"] == "REJECT"
          and current["all"] == nodes[:2] + nodes[3:])
    sample("no-traffic-after-removal")
    put(target, {"name": nodes[3]})
    sample("user-can-reselect-after-removal", "B3")


def verify(args, home, servers):
    cases = []

    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        cases.append(name)

    def serve(server):
        servers.append(start(server))
        return server

    httpd = serve(HTTPServer(("127.0.0.1", 0), Subscription))
    httpd.downloads = []
    origin = f"http://127.0.0.1:{httpd.server_port}"
    probe = serve(HTTPServer(("127.0.0.1", 0), Origin))
    proxies = {}
    policy = {media.VERSION: media, flybit.VERSION: flybit, pair.VERSION: pair}[args.version]
    manual = policy in (flybit, pair)
    provider_name = pair.PROVIDER if policy is pair else media.PROVIDER

    def node(name, label):
        server = TCPServer(("127.0.0.1", 0), Proxy)
        proxies[label] = server
        server.allowed_ports = {httpd.server_port, probe.server_port}
        server.label, server.alive, server.kind, server.delay = label, True, "http", .01
        serve(server)
        return dict(name=name, type="http", server="127.0.0.1", port=server.server_address[1])

    a, b, missing = "/feed?source=A", "/feed?source=B", "/feed?source=empty"
    httpd.feeds = {
        a: [node("日本高速03|BGP|CUCM", "A3"), node("日本专线01|BGP|流媒体", "A1")],
        b: [node("Sydney", "B1"), node("🇭🇰 HK 02", "B2"), node("Frankfurt", "B3"),
            node("任意名称 004", "B4"), node("日本Z01 | IEPL", "B5")],
        missing: [],
    }
    local_file = (pair.DIRECTORY if policy is pair else media.BASE) / LOCAL
    local = load_local(local_file.read_text(encoding="utf-8"))
    group_path = "/proxies/" + urllib.parse.quote(policy.GROUP, safe="")
    first_merge = None
    phases = [("original", a, "A1"), ("changed", b, "B1"), ("restored", a, "A1")]
    if manual:
        # An AnyTLS fixture intentionally has no upstream. This tests decoding
        # and membership only; it cannot prove a real provider's connectivity.
        sink = serve(TCPServer(("127.0.0.1", 0), socketserver.BaseRequestHandler))
        httpd.feeds[b].append(dict(name="首尔 AnyTLS", type="anytls", server="127.0.0.1",
                                   port=sink.server_address[1], password="fixture-only"))
        original = local["proxy-providers"][provider_name]
        if policy is pair:
            check("no-legacy-provider-filter-or-cache", media.PROVIDER not in local["proxy-providers"]
                  and "filter" not in original and "path" not in original)
            old_cache = home / "proxy_provider" / (media.PROVIDER + ".yaml")
        else:
            check("local-still-has-legacy-filter-and-path", "日本" in original["filter"] and bool(original["path"]))
            old_cache = home / original["path"]
        old_cache.parent.mkdir(parents=True, exist_ok=True)
        old_cache.write_text(yaml.safe_dump({"proxies": httpd.feeds[a]}), encoding="utf-8")
        # Compare against the official merge of the unchanged local template.
        # There is no core start or request for the original feed.
        first_merge = merge(args.ruby, args.official_yaml, home, {}, local, policy.DIRECTORY / CLOUD)
        first_merge["proxy-providers"][provider_name].pop("url")
        phases = [("direct-replacement", b, None)]
    for phase, path, label in phases + [("empty", missing, None)]:
        local["proxy-providers"][provider_name]["url"] = origin + path
        merged = merge(args.ruby, args.official_yaml, home, {}, local, policy.DIRECTORY / CLOUD)
        group = next(g for g in merged["proxy-groups"] if g["name"] == policy.GROUP)
        provider = merged["proxy-providers"][provider_name]
        check(phase + "-provider", "filter" not in provider and "path" not in provider and
              provider["url"] == origin + path and provider["override"] == {"additional-prefix": policy.PREFIX})
        normalized = copy.deepcopy(merged)
        normalized["proxy-providers"][provider_name].pop("url")
        if first_merge is None:
            first_merge = normalized
        check(phase + "-only-url-differs", normalized == first_merge)
        # Test the actual HTTP provider and group in isolation. Use the same home
        # across all four starts. No external resources or real credentials.
        provider["health-check"]["url"] = group["url"] = f"http://127.0.0.1:{probe.server_port}/generate_204"
        controller = f"127.0.0.1:{free_port()}"
        config = {"mixed-port": free_port(), "external-controller": controller,
                  "allow-lan": False, "mode": "rule", "geo-auto-update": False,
                  "proxy-providers": {provider_name: provider}, "proxy-groups": [group],
                  "rules": ["MATCH," + policy.GROUP]}
        conf = home / "switch.yaml"
        conf.write_text(yaml.safe_dump(config, allow_unicode=True, sort_keys=False), encoding="utf-8")
        previous = len(httpd.downloads)
        with (home / "switch-core.txt").open("wb") as log:
            core = subprocess.Popen([args.core, "-d", str(home), "-f", str(conf)],
                                    stdout=log, stderr=subprocess.STDOUT)
            try:
                target = "http://" + controller + group_path
                expected = [policy.PREFIX + n["name"] for n in httpd.feeds[path]]
                if manual:
                    expected.insert(0, "REJECT")
                if path == a:
                    expected.reverse()
                if not expected:
                    expected = ["REJECT"]
                state = {}
                deadline = time.monotonic() + 12
                while time.monotonic() < deadline and core.poll() is None:
                    try:
                        with URLLIB.open(target, timeout=1) as response:
                            state = json.loads(response.read())
                        if state["all"] == expected and state["now"] == expected[0]:
                            break
                    except OSError:
                        pass
                    time.sleep(.2)
                if state.get("all") != expected or state.get("now") != expected[0]:
                    log.flush()
                    raise AssertionError((phase, state.get("all"), state.get("now"),
                                          (home / "switch-core.txt").read_text(errors="replace")[-900:]))
                check(phase + "-members-and-selection", True)
                if phase != "restored":
                    check(phase + "-requests-current-url", path in httpd.downloads[previous:])
                if manual and path == b:
                    check("no-legacy-feed-request", a not in httpd.downloads)
                    check("anytls-node-present", policy.PREFIX + "首尔 AnyTLS" in state["all"])
                    exercise_manual(check, target, config["mixed-port"], origin, httpd, path, expected, proxies, provider_name)
                    continue
                before = len(TRAIL)
                connection = http.client.HTTPConnection("127.0.0.1", config["mixed-port"], timeout=4)
                body = None
                try:
                    connection.request("GET", origin + "/sample", headers={"Connection": "close"})
                    body = connection.getresponse().read()
                except (OSError, http.client.HTTPException):
                    if label:
                        raise
                finally:
                    connection.close()
                trail = [x[0] for x in TRAIL[before:] if x[2] == httpd.server_port]
                if label:
                    check(phase + "-uses-expected-proxy", body == b"local-fixture-ok" and label in trail)
                else:
                    check("empty-rejects-without-direct", body != b"local-fixture-ok" and not trail)
            finally:
                if core.poll() is None:
                    core.terminate()
                core.wait(timeout=10)
    return {"version": policy.VERSION, "passed": True, "caseCount": len(cases), "cases": cases,
            "loopbackOnly": True, "realSubscriptionsUsed": False, "formalAcceptance": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", choices=(media.VERSION, flybit.VERSION, pair.VERSION), default=media.VERSION)
    parser.add_argument("--core", required=True)
    parser.add_argument("--ruby", required=True)
    parser.add_argument("--official-yaml", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    if hashlib.sha256(args.official_yaml.read_bytes()).hexdigest() != "1249abf411e1df9e8fe542fb3584f34a27e6e3a587942e5d9f759a32b1bd8261":
        raise ValueError("unexpected OpenClash merge library")
    servers = []
    try:
        with tempfile.TemporaryDirectory(prefix="media-switch-") as directory:
            result = verify(args, Path(directory), servers)
    finally:
        for server in servers:
            server.shutdown()
            server.server_close()
    args.report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
