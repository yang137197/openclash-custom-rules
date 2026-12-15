import copy
import json
import unittest
from unittest.mock import patch

from build_native_failover import DIRECTORY, BASE_DIRECTORY, PROFILE, VERSION, ROOT, build, validate_scope
from strict_yaml import load_yaml


class NativeFailoverTests(unittest.TestCase):
    def setUp(self):
        self.cloud = load_yaml((DIRECTORY / "openclash-overwrite.conf").read_text(encoding="utf-8"), module=True)
        self.local = load_yaml((DIRECTORY / "local-tiktok-proxy.conf").read_text(encoding="utf-8"), module=True)

    def test_only_authorized_group_changes_and_local_bytes_unchanged(self):
        validate_scope(self.cloud, self.local)
        self.assertEqual((DIRECTORY / "local-tiktok-proxy.conf").read_bytes(),
                         (BASE_DIRECTORY / "local-tiktok-proxy.conf").read_bytes())

    def test_version_lifecycle_keeps_candidate_out_of_stable_rolling(self):
        catalog = json.loads((ROOT / "profiles/catalog.json").read_text(encoding="utf-8"))
        profile = catalog["profiles"][PROFILE]
        entry = profile["versions"][VERSION]
        rolling = load_yaml((ROOT / profile["latestModulePath"]).read_text(encoding="utf-8"), module=True)
        if entry["status"] == "candidate":
            self.assertEqual(profile["currentVersion"], "1.0.8")
            self.assertEqual(rolling["proxy-groups!"][0]["type"], "url-test")
        else:
            self.assertEqual(entry["status"], "stable")
            self.assertIn(entry["versionDirectory"], profile["immutableVersionDirectories"])
            if profile["currentVersion"] == VERSION:
                validate_scope(rolling, self.local)
            else:
                self.assertGreater(tuple(map(int, profile["currentVersion"].split("."))),
                                   tuple(map(int, VERSION.split("."))))
                validate_scope(self.cloud, self.local)

    def test_latency_selection_and_other_runtime_changes_are_rejected(self):
        for index in (0, 2, 3):
            cloud = copy.deepcopy(self.cloud)
            cloud["proxy-groups!"][index]["type"] = "url-test"
            with self.assertRaises(ValueError):
                validate_scope(cloud, self.local)
        for mutate in (
            lambda c: c["dns"].update(ipv6=True),
            lambda c: c["proxy-groups!"][0].update(filter="日本"),
            lambda c: c["proxy-groups!"][0].update(use=["dual-liangxinyun"]),
            lambda c: c["proxy-groups!"][1].update(proxies=["DIRECT"]),
            lambda c: c["proxy-groups!"].append(dict(name="GLOBAL", type="fallback", proxies=["DIRECT"])),
            lambda c: c["rules!"].remove("GEOSITE,tiktok,REJECT"),
        ):
            cloud = copy.deepcopy(self.cloud)
            mutate(cloud)
            with self.assertRaises(ValueError):
                validate_scope(cloud, self.local)

    def test_fixed_isp_and_provider_health_changes_are_rejected(self):
        for mutate in (
            lambda l: l["proxies+"][0].update(udp=True),
            lambda l: l["proxies+"][0].update({"dialer-proxy": "DIRECT"}),
            lambda l: l["proxy-providers"]["dual-ikuuu"]["health-check"].update(lazy=True),
        ):
            local = copy.deepcopy(self.local)
            mutate(local)
            with self.assertRaises(ValueError):
                validate_scope(self.cloud, local)

    def test_generator_refuses_published_snapshot(self):
        catalog = json.loads((ROOT / "profiles/catalog.json").read_text(encoding="utf-8"))
        catalog["profiles"][PROFILE]["versions"][VERSION]["status"] = "stable"
        with patch("build_native_failover.json.loads", return_value=catalog):
            with self.assertRaisesRegex(ValueError, "immutable"):
                build()


if __name__ == "__main__":
    unittest.main()
