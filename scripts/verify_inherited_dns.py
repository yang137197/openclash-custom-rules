"""Exercise the approved shared local DNS action with the pinned YAML.rb."""
import copy
import subprocess

import yaml

from build_inherited_dns import BASE, CLOUD, LOCAL, NODE_POLICY, render_local
from strict_yaml import load_yaml


def merge(ruby, lib, home, base, local, cloud_path):
    # The init script writes M/Y/L records. The lower local module executes
    # before the cloud replaces the ordinary business nameserver policy.
    runtime = home / "dns-runtime.yaml"
    manifest = home / "dns-manifest"
    body, action = render_local(local).split("[Overwrite]\n")
    local_yaml = home / "dns-local.yaml"
    cloud_yaml = home / "dns-cloud.yaml"
    runtime.write_text(yaml.safe_dump(base, sort_keys=False), encoding="utf-8")
    local_yaml.write_text(body.split("[YAML]\n")[1], encoding="utf-8")
    cloud_yaml.write_text(cloud_path.read_text(encoding="utf-8").split("[YAML]\n")[1], encoding="utf-8")
    manifest.write_text(f"M local\nY {local_yaml.as_posix()}\nL {action}M cloud\nY {cloud_yaml.as_posix()}\n",
                        encoding="utf-8")
    code = "require 'yaml'; require ARGV.shift; YAML.overwrite_run(*ARGV)"
    result = subprocess.run([ruby, "-EUTF-8:UTF-8", "-e", code, str(lib), str(runtime), str(manifest)],
                            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20)
    if result.returncode or "[Warning]" in result.stdout or "[Error]" in result.stdout:
        raise AssertionError(result.stdout[:1200] + result.stderr[:600])
    return load_yaml(runtime.read_text(encoding="utf-8"))


def verify(args, home, base, local, cloud_path, policy, check, official_merge, *, media_config=None):
    ordinary = "nameserver-policy"
    suffix, url = next(iter(policy.items()))
    host = "jp.entry." + suffix[2:]
    changed = {"+.new-entry.test": "tcp://new-resolver.example.test:8080"}
    old = {"+.old-entry.test": "tcp://old-resolver.example.test:8080"}

    def sample(server, source):
        return dict(base, proxies=[dict(name="source-jp", type="http", server=server, port=12345)],
                    dns={ordinary: source, NODE_POLICY: old})

    def apply(raw):
        return merge(args.ruby, args.official_yaml, home, raw, local, cloud_path)

    absent = apply(base)
    check("no-base-dns-initializes-empty-policy", absent["dns"][NODE_POLICY] == {})
    source = sample(host, {**policy, "+.other.test": url, "+.0.1": url,
                           "geosite:google": url, "geosite:tiktok": url})
    result = apply(source)
    check("inherit-only-source-node-domain", result["dns"][NODE_POLICY] == policy)
    check("business-dns-not-inherited", result["dns"][ordinary] == absent["dns"][ordinary])

    # v1.0.12 with its private placeholders filled from the same synthetic
    # subscription must produce the same complete YAML, including direct rules.
    previous = load_yaml((BASE / LOCAL).read_text(encoding="utf-8"), module=True)
    previous["dns"][NODE_POLICY + "!"] = policy
    previous["proxies+"] = copy.deepcopy(local["proxies+"])
    previous["proxy-providers"] = copy.deepcopy(local["proxy-providers"])
    base_path, prior_local = home / "prior-base.yaml", home / "prior-local.conf"
    base_path.write_text(yaml.safe_dump(source), encoding="utf-8")
    prior_local.write_text("[YAML]\n" + yaml.safe_dump(previous, sort_keys=False), encoding="utf-8")
    reference = official_merge(args.ruby, args.official_yaml, base_path, [prior_local, BASE / CLOUD],
                               home / "prior.yaml")
    reference["rule-providers"]["Manual-Direct"]["payload"] = result["rule-providers"]["Manual-Direct"]["payload"]
    if media_config:
        import build_media_provider as media
        import build_flybit_pair as pair
        if media_config is pair:
            provider = reference["proxy-providers"][pair.PROVIDER]
            check("native-pair-needs-no-legacy-provider-patch",
                  media.PROVIDER not in reference["proxy-providers"] and
                  "filter" not in provider and "path" not in provider and
                  provider["override"] == {"additional-prefix": pair.PREFIX})
        else:
            provider = reference["proxy-providers"][media.PROVIDER]
            provider.pop("path")
            provider.pop("filter")
            provider["override"]["additional-prefix"] = media_config.PREFIX
        media_config.adapt_media_group(next(g for g in reference["proxy-groups"] if g["name"] == media.MEDIA))
        reference["rules"] = media.retarget_rules(reference["rules"], media_config.GROUP)
        check("official-merge-changes-only-media-provider-group-and-targets", reference == result)
    else:
        check("complete-config-matches-v1012-at-identical-payload", reference == result)

    new_url = next(iter(changed.values()))
    cases = [
        ("rotated-tcp-endpoint", host, {suffix: new_url}, {suffix: new_url}),
        ("rotated-suffix-no-stale-key", "ru.new-entry.test", changed, changed),
        ("policy-withdrawn", host, {}, {}),
        ("unrelated-suffix", host + ".other.test", policy, {}),
        ("exact-suffix-apex", suffix[2:], policy, policy),
        ("bad-suffix", host, {"+.test": url}, {}),
        ("port-out-of-range", host, {suffix: "tcp://bad.example.test:65536"}, {}),
        ("endpoint-with-routing-tag", host, {suffix: url + "#DIRECT"}, {}),
        ("mixed-protocol-list", host, {suffix: [url, "system"]}, {}),
        ("tcp-list", host, {suffix: [url, new_url]}, {suffix: [url, new_url]}),
    ]
    for name, server, supplied, expected in cases:
        after = apply(sample(server, supplied))
        check(name, after["dns"][NODE_POLICY] == expected and after["dns"][ordinary] == absent["dns"][ordinary])
    return result
