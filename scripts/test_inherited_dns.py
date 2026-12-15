import copy
import hashlib
import json
import re
import unittest
from unittest.mock import patch

from build_inherited_dns import (BASE, CLOUD, COMMAND, DIRECTORY, LOCAL, LOCAL_PATH, NODE_POLICY,
                                 PROFILE, ROOT, TRAILER, VERSION, build, candidate_modules, load_local,
                                 render_local, validate_scope)
from strict_yaml import load_yaml
from sync_manual_direct import replace_provider
from validate_repository import load_module


class InheritedDnsContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (DIRECTORY / LOCAL).read_text(encoding="utf-8")
        cls.cloud_text = (DIRECTORY / CLOUD).read_text(encoding="utf-8")
        cls.cloud = load_module((DIRECTORY / CLOUD).relative_to(ROOT).as_posix(), cls.cloud_text)
        cls.local = load_module(LOCAL_PATH, cls.raw)

    def test_published_pair_matches_accepted_artifacts(self):
        def read_json(path):
            return json.loads(path.read_text(encoding="utf-8"))

        profile = read_json(ROOT / "profiles/catalog.json")["profiles"][PROFILE]
        entry = profile["versions"][VERSION]
        self.assertEqual(entry["status"], "stable")
        self.assertIn(entry["versionDirectory"], profile["immutableVersionDirectories"])
        evidence = read_json(DIRECTORY / "ENVIRONMENT.json")
        result = read_json(DIRECTORY / "VALIDATION.json")
        self.assertTrue(result["formalAcceptance"])
        self.assertEqual(result["status"], entry["status"])
        self.assertEqual(evidence["testedArtifact"]["commit"], result["acceptedCommit"])
        self.assertEqual(evidence["testedArtifact"]["sha256"], result["artifacts"])
        for name, key in ((CLOUD, "moduleSha256"), (LOCAL, "localTemplateSha256")):
            digest = hashlib.sha256((DIRECTORY / name).read_bytes()).hexdigest()
            self.assertEqual(digest, entry[key])
            self.assertEqual(digest, result["artifacts"][name])

    def test_only_local_pair_can_inherit_node_policy(self):
        payload = validate_scope(self.cloud, self.local)
        previous = load_yaml((BASE / CLOUD).read_text(encoding="utf-8"), module=True)
        previous["rule-providers"]["Manual-Direct"]["payload"] = payload
        self.assertEqual(previous, self.cloud)
        prior = load_yaml((BASE / LOCAL).read_text(encoding="utf-8"), module=True)
        prior["dns"][NODE_POLICY + "!"] = {}
        self.assertEqual(self.local, prior)
        self.assertEqual(render_local(self.local), self.raw)
        self.assertNotIn("FILL_ME_IKUUU_NODE", self.raw)
        self.assertNotIn("[Overwrite]", self.cloud_text)
        self.assertEqual(self.raw.count("ruby_edit "), 1)
        self.assertEqual(self.raw.count("$CONFIG_FILE"), 1)

    def test_no_other_file_accepts_overwrite(self):
        with self.assertRaises(ValueError):
            load_yaml(self.raw, module=True)
        for file in [BASE / LOCAL, DIRECTORY / CLOUD, DIRECTORY.parent.parent / "overwrite" / CLOUD]:
            with self.subTest(file=file), self.assertRaises(ValueError):
                load_module(file.relative_to(ROOT).as_posix(), self.raw)

    def test_setup_copy_blocks_recreate_module_from_both_predecessors(self):
        doc = (DIRECTORY / "SETUP.md").read_text(encoding="utf-8")
        dns, action = re.findall(r"(?ms)^```(?:yaml|ini)\n(.*?)^```$", doc)
        for version in ("v1.0.11", "v1.0.12"):
            old = (DIRECTORY.parent / version / LOCAL).read_text(encoding="utf-8")
            begin, end = old.index("[YAML]\n") + len("[YAML]\n"), old.index("proxy-providers:")
            upgraded = old[:begin] + dns + old[end:].rstrip() + "\n\n" + action
            self.assertEqual(upgraded, self.raw)

    def test_changed_action_and_extra_sections_rejected(self):
        for bad in (self.raw.removesuffix(TRAILER), self.raw + TRAILER, self.raw + COMMAND + "\n",
                    self.raw.replace("ruby_edit ", "ruby_delete "), self.raw.replace("$CONFIG_FILE", "other"),
                    self.raw.replace("tcp://", "https://"), self.raw + "[General]\nRESTART=1\n",
                    self.raw.replace("[YAML]", "[General]\n[YAML]"),
                    self.raw.replace("dns:\n", "dns: {}\ndns:\n")):
            with self.assertRaises(ValueError):
                load_local(bad)

    def test_routing_or_manual_dns_drift_rejected(self):
        for fn in (lambda c, l: c["dns"].update({NODE_POLICY + "!": {}}),
                   lambda c, l: l["dns"].update({NODE_POLICY + "!": {"+.fixed.test": "tcp://resolver.test:80"}}),
                   lambda c, l: c["rules!"].pop(),
                   lambda c, l: c["proxy-groups!"][0].update({"interval": 600}),
                   lambda c, l: l["proxy-providers"]["dual-ikuuu"].update({"interval": 86400}),
                   lambda c, l: l["proxies+"][0].update({"dialer-proxy": "DIRECT"}),
                   lambda c, l: l.update({"<dns>": l.pop("<dns>")})):
            cloud, local = copy.deepcopy((self.cloud, self.local))
            fn(cloud, local)
            with self.assertRaises(ValueError):
                validate_scope(cloud, local)

    def test_daily_manual_direct_updates(self):
        for rules in ([], ["DOMAIN,one.test", "DOMAIN-SUFFIX,two.test", "DOMAIN,one.test"]):
            generated = load_yaml(replace_provider(self.cloud_text, rules), module=True)
            self.assertEqual(validate_scope(generated, self.local), rules)
            self.assertEqual(candidate_modules(rules), (generated, self.local))

    def test_immutable_stable(self):
        catalog = json.loads((ROOT / "profiles/catalog.json").read_text(encoding="utf-8"))
        catalog["profiles"][PROFILE]["versions"][VERSION]["status"] = "stable"
        with patch("build_inherited_dns.json.loads", return_value=catalog):
            with self.assertRaisesRegex(ValueError, "immutable"):
                build()
