"""Build v1.0.11: add one .cn direct rule to the v1.0.10 candidate."""
import copy
import json

from build_dual_subscription import ROOT, PROFILE, dump
from build_russia_routing import validate_scope as validate_russia
from strict_yaml import load_yaml
from sync_manual_direct import parse_payload, validate_payload

VERSION = "1.0.11"
DIRECTORY = ROOT / "profiles" / PROFILE / "versions" / f"v{VERSION}"
BASE_DIRECTORY = DIRECTORY.parent / "v1.0.10"
CN_RULE = "DOMAIN-REGEX,(?i)[.]cn[.]?$,DIRECT"
ANCHOR = "GEOSITE,tiktok,Tiktok美国出口测速"


def candidate_cloud(payload):
    cloud = load_yaml((BASE_DIRECTORY / "openclash-overwrite.conf").read_text(encoding="utf-8"), module=True)
    local = load_yaml((BASE_DIRECTORY / "local-tiktok-proxy.conf").read_text(encoding="utf-8"), module=True)
    validate_russia(cloud, local)
    cloud = copy.deepcopy(cloud)
    cloud["rule-providers"]["Manual-Direct"]["payload"] = validate_payload(payload)
    cloud["rules!"].insert(cloud["rules!"].index(ANCHOR), CN_RULE)
    # The permanent source synchronizer replaces the final provider block up to
    # rules!. Keep Manual-Direct last so future daily updates retain RU providers.
    manual = cloud["rule-providers"].pop("Manual-Direct")
    cloud["rule-providers"]["Manual-Direct"] = manual
    return cloud


def validate_scope(cloud, local):
    payload = validate_payload(cloud["rule-providers"]["Manual-Direct"]["payload"])
    if cloud != candidate_cloud(payload):
        raise ValueError("only one .cn direct rule before business routing is authorized")
    baseline_local = load_yaml((BASE_DIRECTORY / "local-tiktok-proxy.conf").read_text(encoding="utf-8"), module=True)
    if local != baseline_local:
        raise ValueError("local providers and fixed TikTok ISP must remain unchanged")
    return payload


def build():
    catalog = json.loads((ROOT / "profiles/catalog.json").read_text(encoding="utf-8"))
    if catalog["profiles"][PROFILE]["versions"].get(VERSION, {}).get("status") == "stable":
        raise ValueError("published snapshots are immutable")
    payload = parse_payload((ROOT / "rules/manual-direct.yaml").read_text(encoding="utf-8"))
    text = "# v1.0.11 candidate: .cn direct on v1.0.10\n[YAML]\n" + dump(candidate_cloud(payload))
    local_bytes = (BASE_DIRECTORY / "local-tiktok-proxy.conf").read_bytes()
    validate_scope(load_yaml(text, module=True), load_yaml(local_bytes.decode("utf-8"), module=True))
    DIRECTORY.mkdir(parents=True, exist_ok=True)
    (DIRECTORY / "openclash-overwrite.conf").write_text(text, encoding="utf-8", newline="\n")
    (DIRECTORY / "local-tiktok-proxy.conf").write_bytes(local_bytes)
    return payload


if __name__ == "__main__":
    build()
    print(f"Built {PROFILE} v{VERSION}; current manual source retained; stable rolling unchanged")
