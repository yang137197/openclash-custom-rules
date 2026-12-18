import copy
import json
import re
import unittest
from unittest.mock import patch

import build_flybit_pair as pair
import build_flybit_manual as previous
import build_media_provider as media
from build_inherited_dns import CLOUD, LOCAL, LOCAL_PATH, COMMAND, TRAILER, load_local
from strict_yaml import load_yaml
from sync_manual_direct import replace_provider
from validate_repository import load_module


class FlybitPairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cloud_text = (pair.DIRECTORY / CLOUD).read_text(encoding="utf-8")
        cls.raw = (pair.DIRECTORY / LOCAL).read_text(encoding="utf-8")
        cls.local = load_module(pair.LOCAL_PATH, cls.raw)
        cls.cloud = load_yaml(cls.cloud_text, module=True)
        cls.old_local = load_local((media.BASE / LOCAL).read_text(encoding="utf-8"))
        cls.old_cloud = load_yaml((previous.DIRECTORY / CLOUD).read_text(encoding="utf-8"), module=True)

    def test_only_flybit_keys_and_no_media_filter_or_fixed_cache(self):
        providers = self.local["proxy-providers"]
        self.assertEqual(set(providers), {"dual-ikuuu", "dual-flybit"})
        self.assertEqual(providers["dual-flybit"], {
            "type": "http", "url": "FILL_ME_FLYBIT_SUBSCRIPTION_URL", "interval": 3600, "proxy": "DIRECT",
            "override": {"additional-prefix": "Flybit: "},
            "health-check": {"enable": True, "url": "https://www.gstatic.com/generate_204",
                             "interval": 60, "timeout": 5000, "lazy": False, "expected-status": "204"},
        })
        # User domains are independent of provider labels.
        without_domains = replace_provider(self.cloud_text, [])
        self.assertNotRegex(self.raw + without_domains, re.compile(r"liangxinyun|良心云|lxy:|日本专线|日本高速|CUCM", re.I))
        self.assertNotIn("FILL_ME_", self.cloud_text)
        self.assertEqual(len(re.findall("FILL_ME_", self.raw)), 6)
        self.assertEqual([node["name"] for node in self.local["proxies+"]], ["TikTok-ISP-Local"])

    def test_only_provider_wiring_differs_from_previous_candidate(self):
        cloud = copy.deepcopy(self.old_cloud)
        del cloud["proxy-providers"]["dual-liangxinyun"]
        group = next(g for g in cloud["proxy-groups!"] if g["name"] == "Flybit-流媒体")
        group["use"] = ["dual-flybit"]
        cloud["rule-providers"]["Manual-Direct"]["payload"] = self.cloud["rule-providers"]["Manual-Direct"]["payload"]
        self.assertEqual(cloud, self.cloud)
        self.assertEqual((group["type"], group["proxies"]), ("select", ["REJECT"]))
        old, new = copy.deepcopy((self.old_local, self.local))
        old["proxy-providers"].pop("dual-liangxinyun")
        new["proxy-providers"].pop("dual-flybit")
        self.assertEqual(old, new)
        pair.validate_scope(self.cloud, self.local)

    def test_mixed_version_pairs_fail_validation(self):
        with self.assertRaises(ValueError):
            pair.validate_scope(self.cloud, self.old_local)
        with self.assertRaises(ValueError):
            previous.validate_scope(self.old_cloud, self.local)

    def test_only_the_identical_dns_action_in_the_two_exact_template_paths(self):
        old = (media.BASE / LOCAL).read_text(encoding="utf-8")
        self.assertEqual(self.raw.split("[Overwrite]")[1:], old.split("[Overwrite]")[1:])
        self.assertEqual(self.raw.count(COMMAND), 1)
        self.assertNotIn("[Overwrite]", self.cloud_text)
        for path in (LOCAL_PATH, pair.LOCAL_PATH):
            for bad in (self.raw + TRAILER, self.raw.replace(COMMAND, COMMAND + " "), self.raw + "[General]\n",
                        self.raw.replace("ruby_edit", "ruby_delete"), self.raw.replace("tcp://", "https://")):
                with self.subTest(path=path), self.assertRaises(ValueError):
                    load_module(path, bad)
        for path in (pair.LOCAL_PATH.replace(LOCAL, CLOUD), pair.LOCAL_PATH + ".bak",
                     pair.LOCAL_PATH.replace("1.0.16", "1.0.17"), "local-tiktok-proxy.conf"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                load_module(path, self.raw)

    def test_reject_filter_cross_provider_and_selection_drift(self):
        for key, value in (("filter", "JP"), ("path", "stale.yaml"), ("url", "https://example.invalid")):
            local = copy.deepcopy(self.local)
            local["proxy-providers"]["dual-flybit"][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                pair.validate_scope(self.cloud, local)
        for key, value in (("type", "fallback"), ("proxies", ["DIRECT"]), ("use", ["dual-ikuuu"]),
                           ("include-all", True), ("filter", "JP")):
            cloud = copy.deepcopy(self.cloud)
            next(g for g in cloud["proxy-groups!"] if g["name"] == pair.GROUP)[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                pair.validate_scope(cloud, self.local)

    def test_manual_rules_remain_dynamic(self):
        for rules in ([], ["DOMAIN,one.test", "DOMAIN,one.test", "DOMAIN-SUFFIX,liangxinyun.test"]):
            cloud = load_yaml(replace_provider(self.cloud_text, rules), module=True)
            self.assertEqual(pair.validate_scope(cloud, self.local), rules)

    def test_stable_cannot_be_rebuilt(self):
        catalog = json.loads((pair.ROOT / "profiles/catalog.json").read_text(encoding="utf-8"))
        catalog["profiles"][pair.PROFILE]["versions"][pair.VERSION]["status"] = "stable"
        with patch.object(pair.json, "loads", return_value=catalog):
            with self.assertRaisesRegex(ValueError, "immutable"):
                pair.build()
