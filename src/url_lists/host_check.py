"""DNS-only liveness check for hosts a person has already approved."""

from __future__ import annotations

import socket
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Callable, Iterable

from .normalize import target_hostname


def _resolves(hostname: str) -> bool | None:
    """Return True, False for a definite missing name, or None if unsure."""

    try:
        socket.getaddrinfo(hostname, 443, type=socket.SOCK_STREAM)
    except socket.gaierror as error:
        if error.errno in {socket.EAI_NONAME, getattr(socket, "EAI_NODATA", -5)}:
            return False
        return None
    except (OSError, UnicodeError):
        return None
    return True


def find_unresolvable(
    entries: Iterable[dict[str, Any]],
    *,
    resolve: Callable[[str], bool | None] = _resolves,
    workers: int = 32,
) -> dict[str, list[str]]:
    """Group approved exact and path targets whose hostname does not resolve.

    Suffix entries are skipped: a tenant suffix need not resolve by itself.
    Only names are looked up; no approved host is ever contacted.
    """

    targets = [
        entry["target"]
        for entry in entries
        if entry["status"] == "approved" and entry["match"] != "suffix"
    ]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(lambda t: resolve(target_hostname(t)), targets))
    # Ask twice before calling a name dead; resolvers drop queries under load.
    missing = [
        target
        for target, result in zip(targets, results)
        if result is False and resolve(target_hostname(target)) is False
    ]
    unsure = [target for target, result in zip(targets, results) if result is None]
    return {"missing": sorted(missing), "unsure": sorted(unsure)}
