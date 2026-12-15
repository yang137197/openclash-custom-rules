"""Build the Russia-domain candidate on the immutable v1.0.9 baseline."""
import copy
import json

from build_dual_subscription import ROOT, PROFILE, DEFAULT, IK_FILTER, dump
from strict_yaml import load_yaml
from sync_manual_direct import parse_payload, validate_payload

VERSION = "1.0.10"
DIRECTORY = ROOT / "profiles" / PROFILE / "versions" / f"v{VERSION}"
BASE_DIRECTORY = DIRECTORY.parent / "v1.0.9"
RUSSIA = "俄罗斯"
RU_FILTER = r"(?i)(?:🇷🇺|俄罗斯|俄羅斯|Россия|Russia|Moscow|Москва|莫斯科|圣彼得堡|Санкт[-\s]*Петербург|(?:^|[\s:_|/\-])RU(?:[\s:_|/\-]|[0-9]|$))"
IK_PROVIDER_FILTER = "(?i)(?:" + IK_FILTER.removeprefix("(?i)") + "|" + RU_FILTER.removeprefix("(?i)") + ")"
RU_PROVIDER = "ru-services"
RU_CRITICAL = "ru-critical"
RU_URL = "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/category-ru.mrs"
CRITICAL_DOMAINS = ["+.ru", "+.xn--p1ai", "+.ozon.com", "+.vk.com", "+.userapi.com", "+.ozonusercontent.com"]
RU_FIXTURE_URL = "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/153578760b18c9f01ad2e60ec98c59534c88c98e/geo/geosite/category-ru.mrs"
RU_FIXTURE_SHA = "8959489799921c38455e2e44034ab7c74f44be84c2158280058a8be6668660a4"


def russia_rule(provider):
    return (f"AND,((RULE-SET,{provider}),(NOT,((RULE-SET,Manual-Direct))),"
            f"(NOT,((RULE-SET,oc-cn-domain))),(NOT,((GEOIP,CN,no-resolve)))),{RUSSIA}")


def candidate_cloud(payload):
    baseline = load_yaml((BASE_DIRECTORY / "openclash-overwrite.conf").read_text(encoding="utf-8"), module=True)
    cloud = copy.deepcopy(baseline)
    cloud["rule-providers"]["Manual-Direct"]["payload"] = payload
    default = next(g for g in cloud["proxy-groups!"] if g["name"] == DEFAULT)
    ru = dict(copy.deepcopy(default), name=RUSSIA, filter=RU_FILTER)
    cloud["proxy-groups!"].append(ru)
    # Cloud merges after the existing local provider. Broaden only its name
    # filter, preserving URL, credentials, prefix, health checks and cache path.
    cloud["proxy-providers"] = {"dual-ikuuu": {"filter": IK_PROVIDER_FILTER}}
    cloud["rule-providers"][RU_CRITICAL] = dict(type="inline", behavior="domain", payload=CRITICAL_DOMAINS[:])
    cloud["rule-providers"][RU_PROVIDER] = dict(type="http", behavior="domain", format="mrs", proxy=DEFAULT,
        url=RU_URL, path="./rule_provider/ru-services.mrs", interval=86400)
    index = cloud["rules!"].index("GEOSITE,tiktok,REJECT") + 1
    cloud["rules!"][index:index] = [russia_rule(RU_CRITICAL), russia_rule(RU_PROVIDER)]
    return cloud


def validate_scope(cloud, local):
    payload = validate_payload(cloud["rule-providers"]["Manual-Direct"]["payload"])
    if cloud != candidate_cloud(payload):
        raise ValueError("Russia candidate changed fields outside the authorized group/provider/domain-rule scope")
    baseline_local = load_yaml((BASE_DIRECTORY / "local-tiktok-proxy.conf").read_text(encoding="utf-8"), module=True)
    if local != baseline_local:
        raise ValueError("Russia candidate must preserve local credentials, providers and fixed TikTok ISP")
    return payload


def build():
    catalog = json.loads((ROOT / "profiles/catalog.json").read_text(encoding="utf-8"))
    if catalog["profiles"][PROFILE]["versions"].get(VERSION, {}).get("status") == "stable":
        raise ValueError("published snapshots are immutable")
    payload = parse_payload((ROOT / "rules/manual-direct.yaml").read_text(encoding="utf-8"))
    cloud = candidate_cloud(payload)
    local_bytes = (BASE_DIRECTORY / "local-tiktok-proxy.conf").read_bytes()
    validate_scope(cloud, load_yaml(local_bytes.decode("utf-8"), module=True))
    DIRECTORY.mkdir(parents=True, exist_ok=True)
    (DIRECTORY / "openclash-overwrite.conf").write_text(
        "# v1.0.10 candidate: Russia-domain routing on v1.0.9\n[YAML]\n" + dump(cloud), encoding="utf-8", newline="\n")
    (DIRECTORY / "local-tiktok-proxy.conf").write_bytes(local_bytes)
    return payload


if __name__ == "__main__":
    print(f"Built {PROFILE} v{VERSION}; direct entries={len(build())}; stable rolling unchanged")
