import copy
import json
import hashlib
import unittest

from build_russia_routing import (ROOT, PROFILE, DIRECTORY, BASE_DIRECTORY, RUSSIA, RU_FILTER,
    IK_PROVIDER_FILTER, CRITICAL_DOMAINS, RU_URL, validate_scope)
from strict_yaml import load_yaml


class RussiaRoutingTests(unittest.TestCase):
    def setUp(self):
        self.cloud = load_yaml((DIRECTORY / "openclash-overwrite.conf").read_text(encoding="utf-8"), module=True)
        self.local = load_yaml((DIRECTORY / "local-tiktok-proxy.conf").read_text(encoding="utf-8"), module=True)
        self.base = load_yaml((BASE_DIRECTORY / "openclash-overwrite.conf").read_text(encoding="utf-8"), module=True)

    def test_full_scope_and_existing_group_definitions_unchanged(self):
        validate_scope(self.cloud, self.local)
        self.assertEqual(self.cloud["proxy-groups!"][:-1], self.base["proxy-groups!"])
        self.assertEqual((DIRECTORY / "local-tiktok-proxy.conf").read_bytes(),
                         (BASE_DIRECTORY / "local-tiktok-proxy.conf").read_bytes())

    def test_dynamic_russian_names_and_false_positive_boundaries(self):
        for name in ("🇷🇺 俄罗斯Z01 | IEPL", "IK: RU02 | IEPL", "Россия 03", "俄罗斯 12|x1", "Moscow 09", "莫斯科01"):
            self.assertRegex(name, RU_FILTER)
            self.assertRegex(name, IK_PROVIDER_FILTER)
        for name in ("Peru 01", "Brunei 02", "日本Z01 | IEPL", "美国Z01 | IEPL", "Rust 01", "RUBY 01"):
            self.assertNotRegex(name, RU_FILTER)
        self.assertRegex("🇯🇵 日本Z12 | IEPL", IK_PROVIDER_FILTER)
        self.assertNotRegex("🇺🇸 美国Z01 | IEPL", IK_PROVIDER_FILTER)

    def test_manual_direct_and_tiktok_keep_priority_without_changing_routing_tail(self):
        rules = self.cloud["rules!"]
        index = rules.index("GEOSITE,tiktok,REJECT") + 1
        new = rules[index:index+2]
        self.assertEqual(rules[:index] + rules[index+2:], self.base["rules!"])
        for rule in new:
            self.assertTrue(rule.endswith("," + RUSSIA))
            for guard in ("Manual-Direct", "oc-cn-domain", "GEOIP,CN,no-resolve"):
                self.assertIn("(NOT,((" + ("RULE-SET," if guard != "GEOIP,CN,no-resolve" else "") + guard + ")))", rule)
        self.assertIn("+.ru", CRITICAL_DOMAINS)
        self.assertIn("+.xn--p1ai", CRITICAL_DOMAINS)
        self.assertIn("+.ozon.com", CRITICAL_DOMAINS)
        self.assertEqual(self.cloud["rule-providers"]["ru-services"]["url"], RU_URL)

    def test_unrelated_mutations_and_cross_supplier_fallback_are_rejected(self):
        for mutate in (
            lambda c: c["proxy-groups!"][0].update(filter=RU_FILTER),
            lambda c: c["proxy-groups!"][-1].update(type="url-test"),
            lambda c: c["proxy-groups!"][-1].update(use=["dual-liangxinyun"]),
            lambda c: c["proxy-groups!"][-1].update(proxies=["DIRECT"]),
            lambda c: c["dns"].update(ipv6=True),
            lambda c: c["proxy-providers"]["dual-ikuuu"].update(url="not-authorized"),
            lambda c: c["rules!"].remove("GEOSITE,tiktok,REJECT"),
        ):
            changed = copy.deepcopy(self.cloud)
            mutate(changed)
            with self.assertRaises(ValueError):
                validate_scope(changed, self.local)

    def test_same_profile_records_selection_policy_and_valid_rolling_hash(self):
        cat = json.loads((ROOT / "profiles/catalog.json").read_text(encoding="utf-8"))
        profile = cat["profiles"][PROFILE]
        self.assertEqual(profile["versions"]["1.0.10"]["selectionPolicy"], "ordered-fallback-russia")
        self.assertIn(profile["versions"]["1.0.10"]["status"], ("candidate", "stable"))
        self.assertEqual(profile["latestModuleSha256"], hashlib.sha256((ROOT / profile["latestModulePath"]).read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
