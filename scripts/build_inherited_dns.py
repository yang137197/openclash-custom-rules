"""Build the paired OpenClash v1.0.13 modules without accessing any subscription."""
import json

from build_dual_subscription import PROFILE, ROOT, dump
from build_ikuuu_dns import DIRECTORY as BASE, NODE_POLICY, validate_scope as validate_previous
from strict_yaml import load_yaml
from sync_manual_direct import parse_payload, validate_payload

VERSION = "1.0.13"
POLICY = "inherit-ikuuu-tcp-dns"
DIRECTORY = BASE.parent / f"v{VERSION}"
LOCAL = "local-tiktok-proxy.conf"
CLOUD = "openclash-overwrite.conf"
LOCAL_PATH = (DIRECTORY / LOCAL).relative_to(ROOT).as_posix()

# These are constant expressions for OpenClash's built-in ruby_edit. Never
# interpolate subscription text as code. Keep each argument on one line.
LABEL = r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
HOST = rf"(?:{LABEL}[.])+{LABEL}"
MATCH = "('.' + p['server'].to_s.downcase).end_with?(k.split('+').last.downcase)"
EXPRESSION = (
    "(Value.dig('dns','nameserver-policy').is_a?(Hash) ? Value['dns']['nameserver-policy'] : {})"
    ".select { |k,v| "
    rf"k.is_a?(String) && k.match?('\A\+[.]{HOST}\z') && "
    "(v.is_a?(String) || (v.is_a?(Array) && !v.empty?)) && "
    "(v.is_a?(Array) ? v : [v]).all? { |u| "
    rf"u.is_a?(String) && u.match?('\Atcp://{HOST}:[1-9][0-9]{{0,4}}\z') && "
    "u.split(':').last.to_i <= '65535'.to_i } && "
    "Value['proxies'].is_a?(Array) && "
    "Value['proxies'].any? { |p| p.is_a?(Hash) && p['name'] != 'TikTok-ISP-Local' && " + MATCH + " } && "
    "Value['proxies'].none? { |p| p.is_a?(Hash) && p['name'] == 'TikTok-ISP-Local' && " + MATCH + " } }"
)
COMMAND = f"ruby_edit \"$CONFIG_FILE\" \"['dns']['{NODE_POLICY}']\" \"{EXPRESSION}\""
TRAILER = "\n[Overwrite]\n" + COMMAND + "\n"


def candidate_modules(payload):
    cloud, local = (load_yaml((BASE / filename).read_text(encoding="utf-8"), module=True)
                    for filename in (CLOUD, LOCAL))
    validate_previous(cloud, local)
    cloud["rule-providers"]["Manual-Direct"]["payload"] = validate_payload(payload)
    # Clear a stale mapping even if the subscription stops supplying one.
    local["dns"][NODE_POLICY + "!"] = {}
    return cloud, local


def render_local(local):
    return "# Router-local placeholders only. Never publish a filled copy.\n[YAML]\n" + dump(local) + TRAILER


def load_local(text):
    """The only permitted exception to single-section, strictly parsed YAML."""
    body, marker, tail = text.partition("\n[Overwrite]\n")
    if not marker or tail != COMMAND + "\n":
        raise ValueError("local template requires exactly the approved DNS action")
    local = load_yaml(body, module=True)
    if text != render_local(local):
        raise ValueError("unexpected content or noncanonical local module")
    return local


def validate_scope(cloud, local):
    payload = validate_payload(cloud["rule-providers"]["Manual-Direct"]["payload"])
    expected_cloud, expected_local = candidate_modules(payload)
    if cloud != expected_cloud or local != expected_local or list(local) != list(expected_local):
        raise ValueError("v1.0.13 may only inherit the iKuuu node DNS policy")
    return payload


def build():
    catalog = json.loads((ROOT / "profiles/catalog.json").read_text(encoding="utf-8"))
    if catalog["profiles"][PROFILE]["versions"].get(VERSION, {}).get("status") == "stable":
        raise ValueError("published snapshots are immutable")
    payload = parse_payload((ROOT / "rules/manual-direct.yaml").read_text(encoding="utf-8"))
    cloud, local = candidate_modules(payload)
    DIRECTORY.mkdir(parents=True, exist_ok=True)
    text = "# v1.0.13 candidate: node DNS inherited by the local module\n[YAML]\n" + dump(cloud)
    (DIRECTORY / CLOUD).write_text(text, encoding="utf-8", newline="\n")
    (DIRECTORY / LOCAL).write_text(render_local(local), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    build()
