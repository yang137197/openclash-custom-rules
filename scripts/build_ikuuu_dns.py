"""Build v1.0.12 without reading a subscription or a router-local resolver."""
import json

from build_cn_direct import DIRECTORY as BASE_DIRECTORY, validate_scope as validate_cn
from build_dual_subscription import PROFILE, ROOT, dump
from strict_yaml import load_yaml
from sync_manual_direct import parse_payload, validate_payload

VERSION = "1.0.12"
DIRECTORY = BASE_DIRECTORY.parent / f"v{VERSION}"
NODE_POLICY = "proxy-server-nameserver-policy"
PLACEHOLDERS = {"+.FILL_ME_IKUUU_NODE_SUFFIX": "FILL_ME_IKUUU_NODE_DNS_URL"}


def candidate_modules(payload):
    def previous(name):
        return load_yaml((BASE_DIRECTORY / name).read_text(encoding="utf-8"), module=True)

    cloud = previous("openclash-overwrite.conf")
    local = previous("local-tiktok-proxy.conf")
    validate_cn(cloud, local)
    cloud["rule-providers"]["Manual-Direct"]["payload"] = validate_payload(payload)
    # The higher cloud module runs last. Only the private local module can
    # supply this mapping, while all ordinary DNS policies stay cloud-owned.
    del cloud["dns"][NODE_POLICY + "!"]
    # OpenClash copies a missing hash verbatim, including nested "!". Merge
    # an empty hash first via the equivalent bracket key to initialize dns.
    local = {"<dns>": {}, **local}
    local["dns"][NODE_POLICY + "!"] = PLACEHOLDERS.copy()
    return cloud, local


def validate_scope(cloud, local):
    payload = validate_payload(cloud["rule-providers"]["Manual-Direct"]["payload"])
    expected_cloud, expected_local = candidate_modules(payload)
    if cloud != expected_cloud or local != expected_local or list(local).index("<dns>") > list(local).index("dns"):
        raise ValueError("only the iKuuu node DNS policy may move to the placeholder template")
    return payload


def build():
    catalog = json.loads((ROOT / "profiles/catalog.json").read_text(encoding="utf-8"))
    if catalog["profiles"][PROFILE]["versions"].get(VERSION, {}).get("status") == "stable":
        raise ValueError("published snapshots are immutable")
    payload = parse_payload((ROOT / "rules/manual-direct.yaml").read_text(encoding="utf-8"))
    cloud, local = candidate_modules(payload)
    DIRECTORY.mkdir(parents=True, exist_ok=True)
    for filename, data, title in (
        ("openclash-overwrite.conf", cloud, "v1.0.12 candidate: private node DNS supplied by local module"),
        ("local-tiktok-proxy.conf", local, "Router-local placeholders only. Never publish a filled copy."),
    ):
        text = f"# {title}\n[YAML]\n" + dump(data)
        (DIRECTORY / filename).write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    build()
