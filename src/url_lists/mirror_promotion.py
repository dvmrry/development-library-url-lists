"""Select distribution mirrors whose hostname is dedicated to mirroring."""

from __future__ import annotations

import re
from typing import Any

from .normalize import target_hostname


# A host on a distribution's mirror list may also be an organization's ordinary
# website. Only names that announce a download service are safe to match whole.
_DEDICATED_TOKEN = re.compile(
    r"(?:mirror|miroir|spiegel|espejo|ftp|archive|repo|repos|repository|linux|"
    r"debian|deb|ubuntu|centos|fedora|epel|alma|almalinux|rocky|rockylinux|arch|"
    r"archlinux|suse|opensuse|gentoo|alpine|voidlinux|distfiles|distro|distros|"
    r"pkg|pkgs|packages|iso)s?\d*"
)


def has_dedicated_name(hostname: str) -> bool:
    """Report whether a label below the public suffix names a mirror service."""

    labels = hostname.lower().split(".")[:-1]
    if labels and labels[0] == "www":
        return False
    tokens = [token for label in labels for token in label.split("-")]
    return any(
        "mirror" in token or _DEDICATED_TOKEN.fullmatch(token) for token in tokens
    )


def official_mirror_sources(candidate: dict[str, Any]) -> list[dict[str, Any]]:
    """Return current evidence that a distribution itself lists this mirror."""

    return [
        source
        for source in candidate.get("sources", [])
        if source.get("source_category") == "linux_mirrors"
        and source.get("source_role") == "official"
        and not source.get("needs_revalidation")
    ]


def promotable_mirrors(
    candidates: list[dict[str, Any]], *, minimum_lists: int = 1
) -> list[dict[str, Any]]:
    """Select candidates safe to match by exact hostname as Linux mirrors."""

    selected = []
    for candidate in candidates:
        if "linux_mirrors" not in candidate["categories"]:
            continue
        lists = {source["query_id"] for source in official_mirror_sources(candidate)}
        if len(lists) < minimum_lists or ":" in candidate["target"]:
            continue
        if has_dedicated_name(target_hostname(candidate["target"])):
            selected.append(candidate)
    return selected
