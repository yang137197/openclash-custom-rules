import copy
import json
import unittest
from unittest.mock import patch

import build_media_provider as media
from build_inherited_dns import CLOUD, LOCAL, LOCAL_PATH, load_local
from strict_yaml import load_yaml
from sync_manual_direct import replace_provider
from validate_repository import load_module


class ReplaceableMediaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (media.DIRECTORY / CLOUD).read_text(encoding="utf-8")
        cls.cloud = load_yaml(cls.text, module=True)
        cls.base = load_yaml((media.BASE / CLOUD).read_text(encoding="utf-8"), module=True)
        cls.raw = (media.BASE / LOCAL).read_text(encoding="utf-8")
        cls.local = load_local(cls.raw)

    def test_exact_template_reuse_without_new_overwrite_exception(self):
        profiles = json.loads((media.ROOT / "profiles/catalog.json").read_text(encoding="utf-8"))["profiles"]
        entry = profiles[media.PROFILE]["versions"][media.VERSION]
        self.assertEqual(entry["localModuleTemplatePath"], LOCAL_PATH)
        self.assertNotIn("[Overwrite]", self.text)
        self.assertNotIn("FILL_ME_", self.text)
        with self.assertRaises(ValueError):
            load_module((media.DIRECTORY / LOCAL).relative_to(media.ROOT).as_posix(), self.raw)
        media.validate_scope(self.cloud, self.local)

    def test_only_media_destinations_changed(self):
        expected = copy.deepcopy(self.base)
        before = expected["rules!"]
        routes = [i for i, rule in enumerate(before) if rule.endswith("," + media.MEDIA)]
        self.assertTrue(routes)
        for i in routes:
            before[i] = before[i].rsplit(",", 1)[0] + ",流媒体与下载"
        group = next(g for g in expected["proxy-groups!"] if g["name"] == media.MEDIA)
        group["name"] = "流媒体与下载"
        group["filter"] += "`.*"
        expected["proxy-providers"]["dual-liangxinyun"] = {
            "filter-": None, "path-": None, "override": {"additional-prefix": "MEDIA: "},
        }
        # The immutable baseline and a future roll may have different manual lists.
        expected["rule-providers"]["Manual-Direct"]["payload"] = self.cloud["rule-providers"]["Manual-Direct"]["payload"]
        self.assertEqual(expected, self.cloud)
        self.assertEqual(group["use"], ["dual-liangxinyun"])
        self.assertEqual(group["empty-fallback"], "REJECT")
        self.assertEqual(group["type"], "fallback")

    def test_provider_and_group_fail_closed(self):
        for key in ("filter-", "path-", "override"):
            cloud = copy.deepcopy(self.cloud)
            del cloud["proxy-providers"][media.PROVIDER][key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                media.validate_scope(cloud, self.local)
        for key, value in (("use", ["dual-ikuuu"]), ("empty-fallback", "DIRECT"),
                           ("type", "url-test"), ("filter", "日本")):
            cloud = copy.deepcopy(self.cloud)
            next(g for g in cloud["proxy-groups!"] if g["name"] == media.GROUP)[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                media.validate_scope(cloud, self.local)

    def test_dns_tiktok_and_default_route_drift_rejected(self):
        for mutate in (lambda c: c["dns"].update(ipv6=True),
                       lambda c: c["rules!"].remove("GEOSITE,tiktok,REJECT"),
                       lambda c: c["rules!"].append("MATCH,DIRECT")):
            cloud = copy.deepcopy(self.cloud)
            mutate(cloud)
            with self.assertRaises(ValueError):
                media.validate_scope(cloud, self.local)

    def test_manual_updates_remain_independent(self):
        for payload in ([], ["DOMAIN-SUFFIX,one.test", "DOMAIN,one.test", "DOMAIN,one.test"]):
            cloud = load_yaml(replace_provider(self.text, payload), module=True)
            self.assertEqual(media.validate_scope(cloud, self.local), payload)

    def test_builder_cannot_overwrite_released_snapshot(self):
        catalog = json.loads((media.ROOT / "profiles/catalog.json").read_text(encoding="utf-8"))
        catalog["profiles"][media.PROFILE]["versions"][media.VERSION]["status"] = "stable"
        with patch.object(media.json, "loads", return_value=catalog):
            with self.assertRaisesRegex(ValueError, "immutable"):
                media.build()
