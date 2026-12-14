import copy
import json
import unittest
from unittest.mock import patch

from build_ikuuu_dns import (BASE_DIRECTORY, DIRECTORY, NODE_POLICY, PROFILE, ROOT,
                              VERSION, build, candidate_modules, validate_scope)
from strict_yaml import load_yaml
from sync_manual_direct import replace_provider


def module(folder, name):
    return load_yaml((folder / name).read_text(encoding="utf-8"), module=True)


class NodeDnsTests(unittest.TestCase):
    def setUp(self):
        self.cloud = module(DIRECTORY, "openclash-overwrite.conf")
        self.local = module(DIRECTORY, "local-tiktok-proxy.conf")

    def test_only_dns_diff_against_previous_pair(self):
        payload = validate_scope(self.cloud, self.local)
        previous = module(BASE_DIRECTORY, "openclash-overwrite.conf")
        previous["rule-providers"]["Manual-Direct"]["payload"] = payload
        self.assertEqual(previous["dns"].pop(NODE_POLICY + "!"), {})
        self.assertEqual(self.cloud, previous)
        self.assertEqual(self.local.pop("<dns>"), {})
        self.assertEqual(self.local["dns"].pop(NODE_POLICY + "!"),
                         {"+.FILL_ME_IKUUU_NODE_SUFFIX": "FILL_ME_IKUUU_NODE_DNS_URL"})
        self.assertEqual(self.local, module(BASE_DIRECTORY, "local-tiktok-proxy.conf"))

    def test_reject_clear_wrong_scope_and_leaking_resolver(self):
        for change in (
            lambda c, l: c["dns"].update({NODE_POLICY + "!": {}}),
            lambda c, l: c["dns"].update({NODE_POLICY: {"example.test": "tcp://dns.test:8080"}}),
            lambda c, l: c["dns"].pop("proxy-server-nameserver"),
            lambda c, l: l["dns"].update({"nameserver-policy": l["dns"].pop(NODE_POLICY + "!")}),
            lambda c, l: l["dns"].update({NODE_POLICY + "!": {"+.example.test": "tcp://dns.test:8080"}}),
            lambda c, l: l.update({"<dns>": l.pop("<dns>")}),
            lambda c, l: c["proxy-groups!"][0].update(timeout=10000),
            lambda c, l: l["proxies+"][0].update({"dialer-proxy": "DIRECT"}),
        ):
            cloud, local = copy.deepcopy((self.cloud, self.local))
            change(cloud, local)
            with self.assertRaises(ValueError):
                validate_scope(cloud, local)

    def test_daily_sync_retains_candidate_routing_and_dns(self):
        raw = (DIRECTORY / "openclash-overwrite.conf").read_text(encoding="utf-8")
        for payload in ([], ["DOMAIN,a.test", "DOMAIN-SUFFIX,b.test", "DOMAIN,a.test"]):
            updated = load_yaml(replace_provider(raw, payload), module=True)
            self.assertEqual(validate_scope(updated, self.local), payload)
            self.assertEqual(candidate_modules(payload), (updated, self.local))

    def test_stable_version_refuses_rebuild(self):
        catalog = json.loads((ROOT / "profiles/catalog.json").read_text(encoding="utf-8"))
        catalog["profiles"][PROFILE]["versions"][VERSION]["status"] = "stable"
        with patch("build_ikuuu_dns.json.loads", return_value=catalog):
            with self.assertRaisesRegex(ValueError, "immutable"):
                build()
