import copy
import json
import unittest
from unittest.mock import patch

from build_cn_direct import (ROOT, PROFILE, VERSION, DIRECTORY, BASE_DIRECTORY,
                             CN_RULE, ANCHOR, build, candidate_cloud, validate_scope)
from strict_yaml import load_yaml
from sync_manual_direct import parse_payload, replace_provider


class CNDirectTests(unittest.TestCase):
    def setUp(self):
        self.cloud = load_yaml((DIRECTORY / "openclash-overwrite.conf").read_text(encoding="utf-8"), module=True)
        self.local = load_yaml((DIRECTORY / "local-tiktok-proxy.conf").read_text(encoding="utf-8"), module=True)
        self.base = load_yaml((BASE_DIRECTORY / "openclash-overwrite.conf").read_text(encoding="utf-8"), module=True)

    def test_exactly_one_rule_delta_and_local_bytes_unchanged(self):
        validate_scope(self.cloud, self.local)
        rules = self.cloud["rules!"]
        self.assertEqual(rules.count(CN_RULE), 1)
        self.assertEqual(rules.index(CN_RULE) + 1, rules.index(ANCHOR))
        self.assertEqual([r for r in rules if r != CN_RULE], self.base["rules!"])
        self.assertEqual((DIRECTORY / "local-tiktok-proxy.conf").read_bytes(),
                         (BASE_DIRECTORY / "local-tiktok-proxy.conf").read_bytes())

    def test_priority_and_unrelated_mutations_are_rejected(self):
        for mutate in (
            lambda c: c["rules!"].remove(CN_RULE),
            lambda c: c["rules!"].append(CN_RULE),
            lambda c: c["rules!"].insert(0, c["rules!"].pop(c["rules!"].index(CN_RULE))),
            lambda c: c["proxy-groups!"][0].update(type="url-test"),
            lambda c: c["dns"].update(ipv6=True),
            lambda c: c["rules!"].remove("GEOSITE,tiktok,REJECT"),
            lambda c: c["proxy-providers"]["dual-ikuuu"].update(filter="日本"),
        ):
            changed = copy.deepcopy(self.cloud)
            mutate(changed)
            with self.assertRaises(ValueError):
                validate_scope(changed, self.local)

    def test_manual_direct_remains_freely_editable_with_order_and_duplicates(self):
        for payload in ([], ["DOMAIN,one.example", "DOMAIN-SUFFIX,two.example", "DOMAIN,one.example"]):
            cloud = candidate_cloud(payload)
            self.assertEqual(validate_scope(cloud, self.local), payload)

    def test_candidate_copies_current_manual_source(self):
        # Snapshot equality is checked at build time; old fixed snapshots remain
        # valid when daily source data changes later.
        payload = parse_payload((ROOT / "rules/manual-direct.yaml").read_text(encoding="utf-8"))
        self.assertEqual(candidate_cloud(payload)["rule-providers"]["Manual-Direct"]["payload"], payload)

    def test_permanent_source_sync_retains_russia_and_cn_rule(self):
        text = (DIRECTORY / "openclash-overwrite.conf").read_text(encoding="utf-8")
        for payload in ([], ["DOMAIN,one.example", "DOMAIN-SUFFIX,two.example", "DOMAIN,one.example"]):
            synchronized = load_yaml(replace_provider(text, payload), module=True)
            self.assertEqual(validate_scope(synchronized, self.local), payload)

    def test_generator_refuses_published_snapshot(self):
        catalog = json.loads((ROOT / "profiles/catalog.json").read_text(encoding="utf-8"))
        catalog["profiles"][PROFILE]["versions"].setdefault(VERSION, {})["status"] = "stable"
        with patch("build_cn_direct.json.loads", return_value=catalog):
            with self.assertRaisesRegex(ValueError, "immutable"):
                build()


if __name__ == "__main__":
    unittest.main()
