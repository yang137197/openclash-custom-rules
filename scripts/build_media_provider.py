"""v1.0.14 uses the unchanged, published v1.0.13 local module."""
import json
from build_dual_subscription import MEDIA, PROFILE, ROOT, dump
from build_inherited_dns import CLOUD, DIRECTORY as BASE, LOCAL, load_local, validate_scope as validate_base
from strict_yaml import load_yaml
from sync_manual_direct import parse_payload, validate_payload

VERSION = "1.0.14"
DIRECTORY = BASE.parent / f"v{VERSION}"
PROVIDER = "dual-liangxinyun"
POLICY = "replaceable-all-media"
PREFIX = "MEDIA: "
GROUP = "流媒体与下载"


def adapt_media_group(group):
    # Mihomo removes duplicate names after the first match. Keep the legacy
    # numbered order and append all remaining nodes in subscription order.
    group["name"] = GROUP
    group["filter"] += "`.*"


def retarget_rules(rules, target=GROUP):
    return [rule.removesuffix("," + MEDIA) + "," + target if rule.endswith("," + MEDIA)
            else rule for rule in rules]


def original_media_group(cloud):
    return next(g for g in cloud["proxy-groups!"] if g["name"] == MEDIA)


def candidate_modules(payload, *, adapt=adapt_media_group, prefix=PREFIX):
    cloud = load_yaml((BASE / CLOUD).read_text(encoding="utf-8"), module=True)
    local = load_local((BASE / LOCAL).read_text(encoding="utf-8"))
    validate_base(cloud, local)
    cloud["rule-providers"]["Manual-Direct"]["payload"] = validate_payload(payload)
    # Remove the hard-coded cache filename after the local module has run.
    # HTTP providers then use Mihomo's URL-specific default path.
    cloud["proxy-providers"][PROVIDER] = {
        "path-": None, "filter-": None, "override": {"additional-prefix": prefix},
    }
    group = original_media_group(cloud)
    adapt(group)
    cloud["rules!"] = retarget_rules(cloud["rules!"], group["name"])
    return cloud, local


def validate_scope(cloud, local):
    payload = validate_payload(cloud["rule-providers"]["Manual-Direct"]["payload"])
    expected, template = candidate_modules(payload)
    if cloud != expected or local != template:
        raise ValueError("v1.0.14 may only change media selection and its group references")
    return payload


def build(*, version=VERSION, factory=candidate_modules,
          description="replaceable media subscription"):
    catalog = json.loads((ROOT / "profiles/catalog.json").read_text(encoding="utf-8"))
    if catalog["profiles"][PROFILE]["versions"].get(version, {}).get("status") == "stable":
        raise ValueError("published snapshots are immutable")
    payload = parse_payload((ROOT / "rules/manual-direct.yaml").read_text(encoding="utf-8"))
    cloud, _ = factory(payload)
    directory = BASE.parent / f"v{version}"
    directory.mkdir(parents=True, exist_ok=True)
    text = f"# v{version} candidate: {description}\n[YAML]\n" + dump(cloud)
    (directory / CLOUD).write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    build()
