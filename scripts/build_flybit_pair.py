"""Build the v1.0.16 pair with a dedicated Flybit provider and no legacy media settings."""
import json
from copy import deepcopy

import build_flybit_manual as manual
import build_media_provider as media
from build_dual_subscription import PROFILE, ROOT, dump
from build_inherited_dns import CLOUD, LOCAL, render_local
from sync_manual_direct import parse_payload, validate_payload

VERSION = "1.0.16"
DIRECTORY = manual.DIRECTORY.parent / f"v{VERSION}"
LOCAL_PATH = (DIRECTORY / LOCAL).relative_to(ROOT).as_posix()
POLICY = "manual-flybit-pair"
PROVIDER = "dual-flybit"
GROUP = manual.GROUP
PREFIX = manual.PREFIX
URL_PLACEHOLDER = "FILL_ME_FLYBIT_SUBSCRIPTION_URL"


def adapt_media_group(group):
    manual.adapt_media_group(group)
    group["use"] = [PROVIDER]


def candidate_modules(payload):
    cloud, local = manual.candidate_modules(validate_payload(payload))
    # This pair no longer needs the v1.0.15 compatibility patch in the cloud.
    del cloud["proxy-providers"][media.PROVIDER]
    group = next(g for g in cloud["proxy-groups!"] if g["name"] == GROUP)
    group["use"] = [PROVIDER]
    providers = local["proxy-providers"]
    del providers[media.PROVIDER]
    providers[PROVIDER] = {
        "type": "http",
        "url": URL_PLACEHOLDER,
        "interval": 3600,
        "proxy": "DIRECT",
        "override": {"additional-prefix": PREFIX},
        "health-check": deepcopy(providers["dual-ikuuu"]["health-check"]),
    }
    return cloud, local


def validate_scope(cloud, local):
    payload = validate_payload(cloud["rule-providers"]["Manual-Direct"]["payload"])
    expected, template = candidate_modules(payload)
    if cloud != expected or render_local(local) != render_local(template):
        raise ValueError("v1.0.16 requires the matching Flybit-only cloud and local modules")
    return payload


def build():
    catalog = json.loads((ROOT / "profiles/catalog.json").read_text(encoding="utf-8"))
    if catalog["profiles"][PROFILE]["versions"].get(VERSION, {}).get("status") == "stable":
        raise ValueError("published snapshots are immutable")
    payload = parse_payload((ROOT / "rules/manual-direct.yaml").read_text(encoding="utf-8"))
    cloud, local = candidate_modules(payload)
    DIRECTORY.mkdir(parents=True, exist_ok=True)
    text = "# v1.0.16 candidate: Flybit manual selector (dual-flybit)\n[YAML]\n" + dump(cloud)
    (DIRECTORY / CLOUD).write_text(text, encoding="utf-8", newline="\n")
    (DIRECTORY / LOCAL).write_text(render_local(local), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    build()
