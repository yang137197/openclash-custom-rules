import copy
import json
import unittest
from unittest.mock import patch

import build_flybit_manual as flybit
import build_media_provider as media
from build_inherited_dns import CLOUD, LOCAL, LOCAL_PATH, load_local
from strict_yaml import load_yaml
from sync_manual_direct import replace_provider


class FlybitManualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (flybit.DIRECTORY / CLOUD).read_text(encoding="utf-8")
        cls.cloud = load_yaml(cls.text, module=True)
        cls.local = load_local((media.BASE / LOCAL).read_text(encoding="utf-8"))
        cls.catalog = json.loads((media.ROOT / "profiles/catalog.json").read_text(encoding="utf-8"))

    def test_legacy_local_with_unmodified_filter_is_reused(self):
        entry = self.catalog["profiles"][media.PROFILE]["versions"][flybit.VERSION]
        self.assertEqual(entry["localModuleTemplatePath"], LOCAL_PATH)
        self.assertIn("日本", self.local["proxy-providers"]["dual-liangxinyun"]["filter"])
        self.assertNotIn("[Overwrite]", self.text)
        self.assertNotIn("FILL_ME_", self.text)
        flybit.validate_scope(self.cloud, self.local)

    def test_only_second_provider_media_and_its_targets_differ(self):
        base = load_yaml((media.BASE / CLOUD).read_text(encoding="utf-8"), module=True)
        base["rule-providers"]["Manual-Direct"]["payload"] = self.cloud["rule-providers"]["Manual-Direct"]["payload"]
        base["proxy-providers"]["dual-liangxinyun"] = {
            "filter-": None, "path-": None, "override": {"additional-prefix": "Flybit: "},
        }
        group = next(g for g in base["proxy-groups!"] if g["name"] == media.MEDIA)
        del group["filter"]
        group.update(name="Flybit-流媒体", proxies=["REJECT"], type="select")
        self.assertEqual(group["use"], ["dual-liangxinyun"])
        self.assertEqual(group["empty-fallback"], "REJECT")
        changed = 0
        for i, rule in enumerate(base["rules!"]):
            head, target = rule.rsplit(",", 1)
            if target == media.MEDIA:
                base["rules!"][i] = head + ",Flybit-流媒体"
                changed += 1
        self.assertGreater(changed, 0)
        self.assertEqual(self.cloud, base)

    def test_fail_if_selector_can_add_another_source_or_automatically_switch(self):
        for key, val in (("proxies", []), ("proxies", ["DIRECT"]), ("type", "fallback"),
                         ("type", "url-test"), ("filter", "日本"), ("include-all", True),
                         ("use", ["dual-liangxinyun", "dual-ikuuu"]), ("lazy", True)):
            cloud = copy.deepcopy(self.cloud)
            next(g for g in cloud["proxy-groups!"] if g["name"] == "Flybit-流媒体")[key] = val
            with self.subTest(key=key, val=val), self.assertRaises(ValueError):
                flybit.validate_scope(cloud, self.local)

    def test_cannot_retain_old_filter_or_fixed_cache(self):
        for key in ("filter-", "path-"):
            cloud = copy.deepcopy(self.cloud)
            del cloud["proxy-providers"]["dual-liangxinyun"][key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                flybit.validate_scope(cloud, self.local)

    def test_arbitrary_manual_payload_supported(self):
        for payload in ([], ["DOMAIN,one.test", "DOMAIN-SUFFIX,any.test", "DOMAIN,one.test"]):
            cloud = load_yaml(replace_provider(self.text, payload), module=True)
            self.assertEqual(flybit.validate_scope(cloud, self.local), payload)

    def test_cannot_regenerate_published_version(self):
        catalog = copy.deepcopy(self.catalog)
        catalog["profiles"][media.PROFILE]["versions"][flybit.VERSION]["status"] = "stable"
        with patch.object(media.json, "loads", return_value=catalog):
            with self.assertRaisesRegex(ValueError, "immutable"):
                flybit.build()
