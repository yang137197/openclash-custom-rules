"""v1.0.15. Only the second subscription feeds the manual media selector."""
import build_media_provider as media
from sync_manual_direct import validate_payload

VERSION = "1.0.15"
DIRECTORY = media.BASE.parent / f"v{VERSION}"
POLICY = "manual-flybit-only"
GROUP = "Flybit-流媒体"
PREFIX = "Flybit: "


def adapt_media_group(group):
    # Selector uses the first entry if a saved name is missing. Never pick
    # another carrier/region on behalf of the user.
    group.pop("filter")
    group.update(name=GROUP, type="select", proxies=["REJECT"])


def candidate_modules(payload):
    return media.candidate_modules(payload, adapt=adapt_media_group, prefix=PREFIX)


def validate_scope(cloud, local):
    payload = validate_payload(cloud["rule-providers"]["Manual-Direct"]["payload"])
    expected, template = candidate_modules(payload)
    if cloud != expected or local != template:
        raise ValueError("v1.0.15 requires an unfiltered manual media selector with REJECT first")
    return payload


def build():
    media.build(version=VERSION, factory=candidate_modules,
                description="Flybit manual media selector")


if __name__ == "__main__":
    build()
