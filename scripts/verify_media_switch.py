"""Switch only the second subscription URL on a shared, isolated Mihomo home."""
import argparse
import copy
import hashlib
import http.client
import json
from pathlib import Path
import subprocess
import tempfile
import time
import urllib.parse

import yaml

import build_media_provider as media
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

    def node(name, label):
        server = TCPServer(("127.0.0.1", 0), Proxy)
        server.allowed_ports = {httpd.server_port}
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
    local = load_local((media.BASE / LOCAL).read_text(encoding="utf-8"))
    group_path = "/proxies/" + urllib.parse.quote(media.GROUP, safe="")
    first_merge = None
    for phase, path, label in [("original", a, "A1"), ("changed", b, "B1"),
                               ("restored", a, "A1"), ("empty", missing, None)]:
        local["proxy-providers"][media.PROVIDER]["url"] = origin + path
        merged = merge(args.ruby, args.official_yaml, home, {}, local, media.DIRECTORY / CLOUD)
        group = next(g for g in merged["proxy-groups"] if g["name"] == media.GROUP)
        provider = merged["proxy-providers"][media.PROVIDER]
        check(phase + "-provider", "filter" not in provider and "path" not in provider and
              provider["url"] == origin + path and provider["override"] == {"additional-prefix": media.PREFIX})
        normalized = copy.deepcopy(merged)
        normalized["proxy-providers"][media.PROVIDER].pop("url")
        if first_merge is None:
            first_merge = normalized
        check(phase + "-only-url-differs", normalized == first_merge)
        # Test the actual HTTP provider and group in isolation. Use the same home
        # across all four starts. No external resources or real credentials.
        provider["health-check"]["url"] = group["url"] = origin + "/generate_204"
        controller = f"127.0.0.1:{free_port()}"
        config = {"mixed-port": free_port(), "external-controller": controller,
                  "allow-lan": False, "mode": "rule", "geo-auto-update": False,
                  "proxy-providers": {media.PROVIDER: provider}, "proxy-groups": [group],
                  "rules": ["MATCH," + media.GROUP]}
        conf = home / "switch.yaml"
        conf.write_text(yaml.safe_dump(config, allow_unicode=True, sort_keys=False), encoding="utf-8")
        previous = len(httpd.downloads)
        with (home / "switch-core.txt").open("wb") as log:
            core = subprocess.Popen([args.core, "-d", str(home), "-f", str(conf)],
                                    stdout=log, stderr=subprocess.STDOUT)
            try:
                target = "http://" + controller + group_path
                expected = [media.PREFIX + n["name"] for n in httpd.feeds[path]]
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
    return {"version": media.VERSION, "passed": True, "caseCount": len(cases), "cases": cases,
            "loopbackOnly": True, "realSubscriptionsUsed": False, "formalAcceptance": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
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
