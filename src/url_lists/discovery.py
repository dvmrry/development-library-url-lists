"""Free, conservative discovery of public package-repository endpoints."""

from __future__ import annotations

import base64
import hashlib
import json
import math
import os
import sys
import time
from datetime import datetime, timezone
from copy import deepcopy
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any, Iterable
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .catalog import load_catalog, read_json, write_json_atomic
from .extractors import extract_registry_urls
from .normalize import TargetError, extract_urls, normalize_target, target_hostname
from .published_sources import (
    PublishedCollection,
    PublishedSourceError,
    collect_published_sources,
)


TRUSTED_NETWORK_HOSTS = {"api.github.com", "raw.githubusercontent.com"}
MAX_REQUEST_ATTEMPTS = 4
RETRYABLE_STATUS_CODES = frozenset({429, 500, 502, 503, 504})
MAX_RETRY_DELAY_SECONDS = 60.0
MAX_TOTAL_RETRY_SECONDS = 1500.0
THROTTLE_COOLDOWN_SECONDS = 180.0
# Hosted runners often finish only part of the query list before GitHub
# throttles them. Starting each week further along keeps the tail from starving.
WEEKLY_ROTATION_STEP = 8
SOURCE_ROLES = frozenset(
    {
        "configuration",
        "documentation",
        "example",
        "mirror-catalog",
        "official",
        "registry-catalog",
        "test",
    }
)
NON_CONFIGURATION_ROLES = frozenset({"documentation", "example", "test"})
PUBLISHED_CATALOG_ROLES = frozenset({"mirror-catalog", "registry-catalog"})
HARD_REJECTION_FLAGS = frozenset({"documentation-like", "placeholder-like"})
PURL_TYPE_CATEGORIES = {
    "cargo": "rust",
    "cocoapods": "swift",
    "composer": "php",
    "conan": "cpp",
    "conda": "python",
    "cran": "r",
    "docker": "containers",
    "gem": "ruby",
    "golang": "go",
    "hackage": "haskell",
    "hex": "erlang",
    "huggingface": "ai_models",
    "julia": "julia",
    "maven": "jvm",
    "npm": "javascript",
    "nuget": "dotnet",
    "oci": "containers",
    "otp": "erlang",
    "pub": "dart",
    "pypi": "python",
    "swift": "swift",
    "vcpkg": "cpp",
}


class DiscoveryError(RuntimeError):
    """Raised when a trusted discovery source cannot be processed."""


class _TrustedRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        safe_url = _trusted_ascii_url(new_url)
        return super().redirect_request(request, fp, code, message, headers, safe_url)


_OPENER = build_opener(_TrustedRedirectHandler())


def _validate_network_url(url: str) -> None:
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.hostname not in TRUSTED_NETWORK_HOSTS:
        raise DiscoveryError(f"collector refused untrusted network endpoint: {url}")
    if parsed.username is not None or parsed.password is not None:
        raise DiscoveryError("collector refused credentials in a network endpoint")
    if parsed.port not in {None, 443}:
        raise DiscoveryError("collector refused a nonstandard network endpoint port")


def _trusted_ascii_url(url: str) -> str:
    """Validate a collector URL and safely encode attacker-controlled paths."""

    _validate_network_url(url)
    parsed = urlsplit(url)
    authority = parsed.hostname
    if parsed.port == 443:
        authority = f"{authority}:443"
    return urlunsplit(
        (
            "https",
            authority,
            quote(parsed.path, safe="/%:@-._~"),
            quote(parsed.query, safe="=&%"),
            "",
        )
    )


class _RetryBudget:
    """Bound the total time one run may spend waiting on throttled sources.

    Without a shared ceiling, a fully throttled GitHub search would sleep
    through the job timeout and lose the evidence already gathered. Spending
    the budget instead degrades the run into skipped queries, which
    ``collect_github_code`` already reports and survives.
    """

    def __init__(self, total_seconds: float = MAX_TOTAL_RETRY_SECONDS) -> None:
        self.remaining = total_seconds
        self.deferred_hosts: set[str] = set()

    def cool_down(self, hostname: str) -> bool:
        """Wait out a throttled host once more, if the shared budget allows."""

        if hostname not in self.deferred_hosts:
            return False
        granted = self.claim(THROTTLE_COOLDOWN_SECONDS)
        if granted is None:
            return False
        time.sleep(granted)
        self.deferred_hosts.discard(hostname)
        return True

    @property
    def exhausted(self) -> bool:
        return self.remaining <= 0

    def claim(self, seconds: float) -> float | None:
        """Reserve a wait, or refuse and close the budget if it will not fit."""

        if seconds > self.remaining:
            self.remaining = 0.0
            return None
        self.remaining -= seconds
        return seconds


def _is_retryable(error: Exception) -> bool:
    """Distinguish transient throttling from a deterministic rejection.

    Permission errors are terminal; GitHub also uses 403 for rate limiting
    when accompanied by rate-limit headers.
    """

    if isinstance(error, HTTPError):
        if error.code == 403 and error.headers is not None:
            return (
                error.headers.get("Retry-After") is not None
                or error.headers.get("x-ratelimit-remaining") == "0"
            )
        return error.code in RETRYABLE_STATUS_CODES
    return isinstance(error, (URLError, TimeoutError))


def _retry_delay(error: Exception, attempt: int) -> float:
    """Prefer the server's own Retry-After over a guessed backoff."""

    headers = getattr(error, "headers", None)
    if headers is not None:
        try:
            advertised = float(str(headers.get("Retry-After", "")).strip())
        except (TypeError, ValueError):
            advertised = -1.0
        if math.isfinite(advertised) and advertised >= 0:
            return advertised
        try:
            retry_at = parsedate_to_datetime(headers.get("Retry-After", ""))
            return max(0.0, retry_at.timestamp() - time.time())
        except (TypeError, ValueError, OverflowError):
            pass
        if headers.get("x-ratelimit-remaining") == "0":
            try:
                reset_at = float(headers.get("x-ratelimit-reset", ""))
                if math.isfinite(reset_at):
                    return max(0.0, reset_at - time.time()) + 1
            except (TypeError, ValueError):
                pass
    if isinstance(error, HTTPError) and error.code in {403, 429}:
        return MAX_RETRY_DELAY_SECONDS * (2**attempt)
    return min(2.0**attempt, MAX_RETRY_DELAY_SECONDS)


def _throttle_details(error: Exception | None) -> str:
    """Summarize GitHub's own reason for refusing a request."""

    headers = getattr(error, "headers", None)
    if headers is None:
        return ""
    names = ("Retry-After", "x-ratelimit-resource", "x-ratelimit-remaining")
    details = [f"{name.lower()}={headers.get(name)}" for name in names if headers.get(name)]
    try:
        message = json.loads(error.read(2_000)).get("message", "")
    except Exception:  # noqa: BLE001 - diagnostics must never mask the failure
        message = ""
    if message:
        details.append(f"message={message}")
    return f" ({'; '.join(details)})" if details else ""


def rotate_queries(
    queries: list[dict[str, Any]], *, week: int | None = None
) -> list[dict[str, Any]]:
    """Start each week's run at a different query so partial runs add up."""

    if not queries:
        return []
    number = int(time.time() // 604_800) if week is None else week
    offset = number * WEEKLY_ROTATION_STEP % len(queries)
    return queries[offset:] + queries[:offset]


def _get_bytes(
    url: str,
    *,
    token: str | None = None,
    budget: "_RetryBudget | None" = None,
) -> bytes:
    retry_budget = budget if budget is not None else _RetryBudget()
    safe_url = _trusted_ascii_url(url)
    hostname = urlsplit(safe_url).hostname
    if hostname in retry_budget.deferred_hosts:
        raise DiscoveryError(
            f"rate-limited host deferred for this collection pass: {hostname}"
        )
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "development-library-url-lists/0.1",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token and urlsplit(safe_url).hostname == "api.github.com":
        headers["Authorization"] = f"Bearer {token}"
    request = Request(safe_url, headers=headers)
    last_error: Exception | None = None
    for attempt in range(MAX_REQUEST_ATTEMPTS):
        try:
            with _OPENER.open(request, timeout=30) as response:
                return response.read(2_000_001)
        except (HTTPError, URLError, TimeoutError, UnicodeError) as error:
            last_error = error
            if attempt + 1 >= MAX_REQUEST_ATTEMPTS or not _is_retryable(error):
                break
            granted = retry_budget.claim(_retry_delay(error, attempt))
            if granted is None:
                break
            time.sleep(granted)
    if (
        isinstance(last_error, HTTPError)
        and last_error.code in {403, 429}
        and _is_retryable(last_error)
    ):
        # A new query uses the same service quota. Do not send it immediately
        # after abandoning an advertised wait or exhausting throttle retries.
        retry_budget.deferred_hosts.add(hostname)
    raise DiscoveryError(
        f"trusted source request failed for {safe_url}: {last_error}"
        f"{_throttle_details(last_error)}"
    ) from last_error


def _get_json(
    url: str,
    *,
    token: str | None = None,
    budget: "_RetryBudget | None" = None,
) -> Any:
    content = _get_bytes(url, token=token, budget=budget)
    if len(content) > 2_000_000:
        raise DiscoveryError(f"trusted source response is too large: {url}")
    try:
        return json.loads(content)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise DiscoveryError(f"trusted source returned invalid JSON: {url}") from error


def _get_text(
    url: str,
    *,
    token: str | None = None,
    budget: "_RetryBudget | None" = None,
) -> str:
    content = _get_bytes(url, token=token, budget=budget)
    if len(content) > 2_000_000:
        raise DiscoveryError(f"trusted source response is too large: {url}")
    try:
        return content.decode("utf-8")
    except UnicodeDecodeError as error:
        raise DiscoveryError(
            f"trusted source returned non-UTF-8 text: {url}"
        ) from error


def _source_role(path: str) -> str:
    """Classify evidence without treating documentation as production config."""

    normalized = path.replace("\\", "/").lower().strip("/")
    parts = tuple(part for part in normalized.split("/") if part)
    directories = set(parts[:-1])
    filename = parts[-1] if parts else ""
    if (
        filename.startswith(("readme", "contributing"))
        or filename.endswith((".md", ".mdx", ".rst", ".adoc", ".asciidoc"))
        or directories.intersection({"doc", "docs", "documentation"})
    ):
        return "documentation"
    if directories.intersection(
        {"fixture", "fixtures", "spec", "specs", "test", "tests", "testing"}
    ):
        return "test"
    if directories.intersection(
        {"demo", "demos", "example", "examples", "sample", "samples"}
    ):
        return "example"
    return "configuration"


def _safe_log_text(value: str, *, maximum: int = 160) -> str:
    """Sanitize untrusted text for log output.

    Strips control characters (defeating log/workflow-command injection via
    hostile repository or path names) and truncates to a bounded length.
    """

    cleaned = "".join(
        character if character.isprintable() else "?" for character in value
    )
    cleaned = cleaned.replace("%", "%25")
    return cleaned[:maximum]


def collect_github_code(
    queries: Iterable[dict[str, Any]],
    *,
    token: str,
    delay_seconds: float = 7.0,
    metrics: dict[str, Any] | None = None,
) -> list[dict[str, str]]:
    """Collect URLs from public package-manager configuration on GitHub."""

    observations: list[dict[str, str]] = []
    extraction_failures = 0
    failed_queries = 0
    retry_budget = _RetryBudget()
    query_list = list(queries)
    metrics = metrics if metrics is not None else {}
    metrics.update(
        queries_total=len(query_list),
        queries_completed=0,
        queries_failed=0,
        files_retrieved=0,
        files_failed=0,
        extraction_failures=0,
    )
    for query_index, query in enumerate(query_list):
        query_id = query["id"]
        ecosystem = query["ecosystem"]
        search_text = query["query"]
        extractor = query["extractor"]
        keys = query.get("keys", [])
        maximum = min(int(query.get("max_results", 10)), 100)
        search_url = (
            "https://api.github.com/search/code"
            f"?q={quote(search_text)}&per_page={maximum}"
        )
        retry_budget.cool_down("api.github.com")
        try:
            result = _get_json(search_url, token=token, budget=retry_budget)
            metrics["queries_completed"] += 1
        except DiscoveryError as error:
            # GitHub code search throttles routinely. One exhausted query must
            # not discard the evidence every other query already gathered.
            failed_queries += 1
            metrics["queries_failed"] += 1
            result = {}
            print(
                "Search query failed and was skipped: "
                f"query={_safe_log_text(query_id)} "
                f"error={_safe_log_text(str(error))}",
                file=sys.stderr,
            )
        for item in result.get("items", []):
            content_url = item.get("url")
            evidence_url = item.get("html_url")
            source_path = item.get("path")
            repository = item.get("repository", {}).get("full_name")
            if not all(
                isinstance(value, str) and value
                for value in (content_url, evidence_url, source_path, repository)
            ):
                continue
            try:
                document = _get_json(content_url, token=token, budget=retry_budget)
            except DiscoveryError:
                metrics["files_failed"] += 1
                continue
            metrics["files_retrieved"] += 1
            encoded = document.get("content")
            if document.get("encoding") != "base64" or not isinstance(encoded, str):
                continue
            try:
                decoded_bytes = base64.b64decode(
                    "".join(encoded.split()),
                    validate=True,
                )
                decoded = decoded_bytes.decode("utf-8")
            except (ValueError, UnicodeDecodeError):
                continue
            content_sha256 = hashlib.sha256(decoded_bytes).hexdigest()
            try:
                discovered_urls = extract_registry_urls(
                    decoded,
                    extractor,
                    keys=keys,
                )
            except Exception as error:  # noqa: BLE001 - untrusted input boundary
                # A single degenerate or hostile public file must never abort
                # the whole discovery run; skip it, but report it so a
                # systemic parser regression cannot hide behind a green run.
                extraction_failures += 1
                metrics["extraction_failures"] += 1
                print(
                    "Extraction failed and was skipped: "
                    f"query={_safe_log_text(query_id)} "
                    f"repository={_safe_log_text(repository)} "
                    f"path={_safe_log_text(source_path)} "
                    f"error={_safe_log_text(type(error).__name__)}",
                    file=sys.stderr,
                )
                continue
            for discovered_url in discovered_urls:
                observations.append(
                    {
                        "category": ecosystem,
                        "discovered_url": discovered_url,
                        "query_id": query_id,
                        "extractor": extractor,
                        "source": evidence_url,
                        "source_kind": "github-code",
                        "source_path": source_path,
                        "source_role": _source_role(source_path),
                        "repository": repository,
                        "content_sha256": content_sha256,
                    }
                )
        if (
            query_index + 1 < len(query_list)
            and delay_seconds
            and "api.github.com" not in retry_budget.deferred_hosts
        ):
            time.sleep(delay_seconds)
    if extraction_failures:
        print(
            f"Discovery skipped {extraction_failures} file(s) whose "
            "extraction failed; see warnings above.",
            file=sys.stderr,
        )
    if failed_queries:
        print(
            f"Discovery skipped {failed_queries} of {len(query_list)} search "
            "queries that could not be completed; see warnings above.",
            file=sys.stderr,
        )
    if query_list and failed_queries == len(query_list):
        # A total outage must not masquerade as a clean run with no new evidence.
        raise DiscoveryError(
            "every GitHub search query failed; refusing to report an empty "
            "discovery run"
        )
    return observations


def collect_purl_definitions() -> list[dict[str, str]]:
    """Collect registry-like URLs from official Package-URL type definitions."""

    observations: list[dict[str, str]] = []
    index_url = (
        "https://raw.githubusercontent.com/package-url/purl-spec/"
        "main/purl-types-index.json"
    )
    available_types = _get_json(index_url)
    if not isinstance(available_types, list):
        raise DiscoveryError("Package-URL type index has an unexpected shape")

    for purl_type, category in PURL_TYPE_CATEGORIES.items():
        if purl_type not in available_types:
            continue
        source_url = (
            "https://raw.githubusercontent.com/package-url/purl-spec/main/"
            f"docs/types/definitions/{purl_type}-definition.md"
        )
        document = _get_text(source_url)
        content_sha256 = hashlib.sha256(document.encode("utf-8")).hexdigest()
        for line in document.splitlines():
            if not line.strip().lower().startswith("- **default repository url:**"):
                continue
            for discovered_url in extract_urls(line):
                observations.append(
                    {
                        "category": category,
                        "discovered_url": discovered_url,
                        "query_id": f"purl-{purl_type}-default",
                        "extractor": "purl-default-repository",
                        "source": source_url,
                        "source_kind": "purl-definition",
                        "source_path": (
                            f"docs/types/definitions/{purl_type}-definition.md"
                        ),
                        "source_role": "official",
                        "repository": "package-url/purl-spec",
                        "content_sha256": content_sha256,
                    }
                )
    return observations


def _is_excluded(hostname: str, exclusions: dict[str, Any]) -> bool:
    exact = {value.lower() for value in exclusions.get("exact_hosts", [])}
    suffixes = {value.lower() for value in exclusions.get("suffixes", [])}
    shared = {value.lower() for value in exclusions.get("shared_hosts", [])}
    if hostname in exact:
        return True
    if any(hostname.endswith(suffix) for suffix in suffixes):
        return True
    return any(hostname == value or hostname.endswith(f".{value}") for value in shared)


def _is_covered(
    target: str,
    catalog_entries: Iterable[dict[str, Any]],
    category: str | None = None,
) -> bool:
    hostname = target_hostname(target)
    for entry in catalog_entries:
        if entry["status"] != "approved":
            continue
        if category is not None and category not in entry.get("categories", []):
            continue
        known = entry["target"]
        if entry["match"] == "suffix":
            suffix = known.lstrip(".")
            if hostname == suffix or hostname.endswith(f".{suffix}"):
                return True
        elif entry["match"] == "path":
            if target == known or target.startswith(f"{known}/"):
                return True
        else:
            known_host = target_hostname(known)
            if hostname == known_host:
                return True
    return False


def filter_observations(
    observations: Iterable[dict[str, str]],
    *,
    exclusions: dict[str, Any],
    catalog_entries: Iterable[dict[str, Any]],
    rejected_targets: Iterable[str] = (),
) -> list[dict[str, str]]:
    """Normalize and conservatively filter untrusted observations."""

    rejected = set(rejected_targets)
    catalog_entries = list(catalog_entries)
    filtered: list[dict[str, str]] = []
    for observation in observations:
        try:
            target = normalize_target(
                observation["discovered_url"],
                preserve_path=False,
            )
            repository_url = normalize_target(observation["discovered_url"])
            hostname = target_hostname(target)
        except (KeyError, ValueError):
            continue
        if target in rejected:
            continue
        if _is_excluded(hostname, exclusions):
            continue
        if _is_covered(target, catalog_entries, observation["category"]):
            continue
        if HARD_REJECTION_FLAGS.intersection(_review_flags(target)):
            continue
        normalized = dict(observation)
        normalized["target"] = target
        normalized["repository_url"] = repository_url
        del normalized["discovered_url"]
        filtered.append(normalized)
    return filtered


def _confidence(
    sources: list[dict[str, str]],
    review_flags: Iterable[str] = (),
) -> str:
    if "retired-service" in review_flags:
        return "low"
    sources = [source for source in sources if not source.get("needs_revalidation")]
    if any(source.get("source_kind") == "purl-definition" for source in sources):
        return "high"
    if any(
        source.get("source_kind") == "published-list"
        and source.get("source_role") == "official"
        for source in sources
    ):
        return "high"
    if any(source.get("source_role") in PUBLISHED_CATALOG_ROLES for source in sources):
        return "medium"
    repositories = {
        source["repository"]
        for source in sources
        if source.get("source_role", "configuration") == "configuration"
    }
    fingerprints = {
        source.get("content_sha256") or f"repository:{source['repository']}"
        for source in sources
        if source.get("source_role", "configuration") == "configuration"
    }
    independent_evidence = min(len(repositories), len(fingerprints))
    if independent_evidence >= 3:
        return "high"
    if independent_evidence >= 2:
        return "medium"
    return "low"


def _review_flags(
    target: str,
    sources: Iterable[dict[str, str]] = (),
) -> list[str]:
    hostname = target_hostname(target)
    flags: list[str] = []
    if (
        hostname.startswith(("doc.", "docs.", "documentation."))
        or hostname == "wikipedia.org"
        or hostname.endswith(".wikipedia.org")
        or hostname.endswith((".readthedocs.io", ".readthedocs.org"))
    ):
        flags.append("documentation-like")
    placeholder_labels = {
        "company",
        "example",
        "myhost",
        "mycompany",
        "placeholder",
        "youappname",
        "yourapp",
        "yourappname",
        "yourcompany",
        "yourdomain",
        "yourorg",
        "xxx",
        "yyy",
        "zzz",
    }
    if any(label in placeholder_labels for label in hostname.split(".")):
        flags.append("placeholder-like")
    if ":" in target.split("/", 1)[0]:
        flags.append("nonstandard-port")
    source_list = list(sources)
    if any(source.get("needs_revalidation") for source in source_list):
        flags.append("evidence-needs-revalidation")
    if source_list and all(
        source.get("source_role", "configuration") in NON_CONFIGURATION_ROLES
        for source in source_list
    ):
        flags.append("non-configuration-evidence-only")
    if hostname == "bintray.com" or hostname.endswith(".bintray.com"):
        flags.append("retired-service")
    return flags


def merge_candidates(
    current: dict[str, Any],
    observations: Iterable[dict[str, str]],
    *,
    today: str | None = None,
) -> tuple[dict[str, Any], int]:
    """Merge evidence without deleting candidates or manufacturing churn."""

    if current.get("schema_version") != 1 or not isinstance(
        current.get("candidates"), list
    ):
        raise DiscoveryError("unsupported candidates document")
    observed_date = today or datetime.now(timezone.utc).date().isoformat()
    by_target: dict[str, dict[str, Any]] = {
        candidate["target"]: deepcopy(candidate) for candidate in current["candidates"]
    }
    additions = 0

    for candidate in by_target.values():
        sources = candidate.get("sources", [])
        review_flags = _review_flags(candidate["target"], sources)
        candidate["confidence"] = _confidence(sources, review_flags)
        candidate["review_flags"] = review_flags

    for observation in observations:
        target = observation["target"]
        source = {
            key: observation[key] for key in ("source", "source_kind", "repository")
        }
        source["source_category"] = observation["category"]
        for key in (
            "content_sha256",
            "extractor",
            "query_id",
            "repository_url",
            "seed_sha256",
            "source_ecosystem",
            "source_path",
            "source_role",
        ):
            value = observation.get(key)
            if isinstance(value, str) and value:
                source[key] = value
        candidate = by_target.get(target)
        if candidate is None:
            candidate = {
                "target": target,
                "match": "exact",
                "categories": [],
                "confidence": "low",
                "first_seen": observed_date,
                "last_evidence_change": observed_date,
                "sources": [],
            }
            by_target[target] = candidate

        categories = set(candidate.get("categories", []))
        candidate_sources = candidate.setdefault("sources", [])
        source_identity = _source_identity(source)
        existing_source = next(
            (
                item
                for item in candidate_sources
                if _source_identity(item) == source_identity
            ),
            None,
        )
        changed = False
        if observation["category"] not in categories:
            categories.add(observation["category"])
            changed = True
        if existing_source is None:
            candidate_sources.append(source)
            changed = True
            additions += 1
        else:
            if existing_source.pop("needs_revalidation", None):
                changed = True
            for key, value in source.items():
                if existing_source.get(key) != value:
                    existing_source[key] = value
                    changed = True
        candidate["categories"] = sorted(categories)
        candidate["sources"] = sorted(
            candidate_sources,
            key=lambda item: (
                item["source_kind"],
                item["repository"],
                item["source"],
            ),
        )
        review_flags = _review_flags(target, candidate["sources"])
        candidate["confidence"] = _confidence(candidate["sources"], review_flags)
        candidate["review_flags"] = review_flags
        if changed:
            candidate["last_evidence_change"] = observed_date

    candidates = sorted(
        by_target.values(),
        key=lambda item: item["target"].lstrip("."),
    )
    return {"schema_version": 1, "candidates": candidates}, additions


def _source_identity(source: dict[str, str]) -> tuple[str, str, str]:
    source_path = source.get("source_path")
    location = f"path:{source_path}" if source_path else f"url:{source['source']}"
    return source["source_kind"], source["repository"], location


def merge_candidate_snapshots(
    current: dict[str, Any], previous: dict[str, Any]
) -> dict[str, Any]:
    """Restore automation evidence without replacing locally imported evidence."""
    result = deepcopy(current)
    by_target = {c["target"]: c for c in result["candidates"]}
    stale = previous.get("discovery_rules_sha256") != current.get(
        "discovery_rules_sha256"
    )
    for original in previous["candidates"]:
        candidate = deepcopy(original)
        if stale:
            for source in candidate["sources"]:
                source["needs_revalidation"] = True
        existing = by_target.get(candidate["target"])
        if existing is None:
            by_target[candidate["target"]] = candidate
            continue
        existing["categories"] = sorted(
            set(existing["categories"]) | set(candidate["categories"])
        )
        identities = {_source_identity(s) for s in existing["sources"]}
        existing["sources"].extend(
            s for s in candidate["sources"] if _source_identity(s) not in identities
        )
    result["candidates"] = sorted(by_target.values(), key=lambda c: c["target"])
    merged, _ = merge_candidates(result, [])
    result["candidates"] = merged["candidates"]
    return result


def reconcile_published_snapshot(
    document: dict[str, Any],
    observations: Iterable[dict[str, str]],
    *,
    successful_query_ids: Iterable[str],
    today: str | None = None,
) -> dict[str, Any]:
    """Remove mirror/registry evidence absent from a successfully refreshed feed."""

    successful = set(successful_query_ids)
    if not successful:
        return document
    observed = {
        (
            observation["target"],
            observation.get("query_id"),
            observation.get("source_path") or observation["source"],
        )
        for observation in observations
        if observation.get("source_kind") == "published-list"
        and observation.get("query_id") in successful
    }
    observed_date = today or datetime.now(timezone.utc).date().isoformat()
    candidates = []
    for original in document.get("candidates", []):
        candidate = dict(original)
        sources = []
        removed = False
        for source in candidate.get("sources", []):
            query_id = source.get("query_id")
            location = source.get("source_path") or source.get("source")
            identity = (candidate["target"], query_id, location)
            if (
                source.get("source_kind") == "published-list"
                and query_id in successful
                and identity not in observed
            ):
                removed = True
                continue
            sources.append(source)
        if not sources:
            continue
        if removed:
            candidate["sources"] = sources
            source_categories = {
                source["source_category"]
                for source in sources
                if isinstance(source.get("source_category"), str)
            }
            if all(
                isinstance(source.get("source_category"), str) for source in sources
            ):
                candidate["categories"] = sorted(source_categories)
            review_flags = _review_flags(candidate["target"], sources)
            candidate["confidence"] = _confidence(sources, review_flags)
            candidate["review_flags"] = review_flags
            candidate["last_evidence_change"] = observed_date
        candidates.append(candidate)
    result = dict(document)
    result["candidates"] = sorted(
        candidates,
        key=lambda item: item["target"].lstrip("."),
    )
    return result


def _discovery_rules_sha256(
    root: Path,
    queries: dict[str, Any],
    exclusions: dict[str, Any],
) -> str:
    """Fingerprint the configuration and code that decide candidate inclusion."""

    digest = hashlib.sha256()
    for label, value in (("queries", queries), ("exclusions", exclusions)):
        digest.update(label.encode("utf-8"))
        digest.update(
            json.dumps(
                value,
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=True,
            ).encode("utf-8")
        )
    for relative_path in (
        "src/url_lists/discovery.py",
        "src/url_lists/extractors.py",
        "src/url_lists/normalize.py",
        "src/url_lists/published_sources.py",
        "src/url_lists/seed_import.py",
    ):
        try:
            content = (root / relative_path).read_text(encoding="utf-8")
        except OSError as error:
            raise DiscoveryError(
                f"cannot fingerprint discovery rule file {relative_path}: {error}"
            ) from error
        digest.update(relative_path.encode("utf-8"))
        digest.update(content.replace("\r\n", "\n").encode("utf-8"))
    return digest.hexdigest()


def _reconcile_current_candidates(
    current: dict[str, Any],
    *,
    rules_sha256: str,
    exclusions: dict[str, Any],
    catalog_entries: Iterable[dict[str, Any]],
    rejected_targets: Iterable[str],
) -> dict[str, Any]:
    """Reapply inclusion policy and retain stale evidence for explicit review."""

    if current.get("schema_version") != 1 or not isinstance(
        current.get("candidates"), list
    ):
        raise DiscoveryError("unsupported candidates document")
    reconciled = {
        "schema_version": 1,
        "discovery_rules_sha256": rules_sha256,
        "candidates": [],
    }
    rules_changed = current.get("discovery_rules_sha256") != rules_sha256

    rejected = set(rejected_targets)
    for original in current["candidates"]:
        candidate = deepcopy(original)
        try:
            target = normalize_target(candidate["target"], preserve_path=False)
            hostname = target_hostname(target)
        except (KeyError, TargetError, TypeError):
            continue
        if target in rejected:
            continue
        if _is_excluded(hostname, exclusions):
            continue
        candidate["categories"] = [
            category
            for category in candidate.get("categories", [])
            if not _is_covered(target, catalog_entries, category)
        ]
        if not candidate["categories"] or not candidate.get("sources"):
            continue
        if HARD_REJECTION_FLAGS.intersection(
            _review_flags(target, candidate.get("sources", []))
        ):
            continue
        if rules_changed:
            for source in candidate["sources"]:
                source["needs_revalidation"] = True
        flags = _review_flags(target, candidate["sources"])
        candidate["review_flags"] = flags
        candidate["confidence"] = _confidence(candidate["sources"], flags)
        reconciled["candidates"].append(candidate)
    return reconciled


def run_network_discovery(
    root: Path,
    *,
    token: str | None = None,
    metrics: dict[str, Any] | None = None,
    code_search: bool = True,
) -> int:
    """Run all collectors and persist newly evidenced candidates."""

    github_token = token or os.environ.get("GITHUB_TOKEN")
    metrics = metrics if metrics is not None else {}
    metrics.update(status="failed", failed_sources=[], refreshed_sources=[])
    if not github_token:
        raise DiscoveryError("GITHUB_TOKEN is required for GitHub code search")

    queries_document = read_json(root / "data" / "search_queries.json")
    queries = queries_document.get("queries", [])
    exclusions = read_json(root / "data" / "discovery_exclusions.json")
    rejections = read_json(root / "data" / "rejections.json")
    if rejections.get("schema_version") != 1 or not isinstance(
        rejections.get("rejections"), list
    ):
        raise DiscoveryError("unsupported rejections document")
    catalog = load_catalog(root)
    observations = []
    try:
        if code_search:
            observations.extend(
                collect_github_code(
                    rotate_queries(queries), token=github_token, metrics=metrics
                )
            )
            metrics["refreshed_sources"].append("github-code")
    except DiscoveryError as error:
        metrics["failed_sources"].append("github-code")
        print(
            f"GitHub discovery incomplete: {_safe_log_text(str(error))}",
            file=sys.stderr,
        )
    try:
        observations.extend(collect_purl_definitions())
        metrics["refreshed_sources"].append("package-url")
    except DiscoveryError as error:
        metrics["failed_sources"].append("package-url")
        print(
            f"Package-URL discovery incomplete: {_safe_log_text(str(error))}",
            file=sys.stderr,
        )
    try:
        published = collect_published_sources()
    except PublishedSourceError as error:
        # Third-party catalogs are supplementary. Their outage must not discard
        # the code-search and Package-URL evidence already gathered; an empty
        # successful_query_ids also leaves the published snapshot untouched.
        published = PublishedCollection(
            observations=[],
            successful_query_ids=frozenset(),
            failed_query_ids=frozenset(),
        )
        print(
            "Published source discovery was skipped entirely: "
            f"{_safe_log_text(str(error))}",
            file=sys.stderr,
        )
        metrics["failed_sources"].append("published-catalogs")
    metrics["refreshed_sources"].extend(sorted(published.successful_query_ids))
    metrics["failed_sources"].extend(sorted(published.failed_query_ids))
    if not metrics["refreshed_sources"]:
        raise DiscoveryError("all discovery sources failed; previous evidence retained")
    observations.extend(published.observations)
    observations = filter_observations(
        observations,
        exclusions=exclusions,
        catalog_entries=catalog["entries"],
        rejected_targets={
            rejection["target"] for rejection in rejections["rejections"]
        },
    )

    candidates_path = root / "data" / "candidates.json"
    original = read_json(candidates_path)
    rules_sha256 = _discovery_rules_sha256(root, queries_document, exclusions)
    current = _reconcile_current_candidates(
        original,
        rules_sha256=rules_sha256,
        exclusions=exclusions,
        catalog_entries=catalog["entries"],
        rejected_targets={
            rejection["target"] for rejection in rejections["rejections"]
        },
    )
    merged, additions = merge_candidates(current, observations)
    merged = reconcile_published_snapshot(
        merged,
        observations,
        successful_query_ids=published.successful_query_ids,
    )
    merged["discovery_rules_sha256"] = rules_sha256
    if merged != original:
        write_json_atomic(candidates_path, merged)
    metrics.update(
        status="partial"
        if metrics["failed_sources"]
        or any(
            metrics.get(key, 0)
            for key in ("queries_failed", "files_failed", "extraction_failures")
        )
        else "complete",
        evidence_added=additions,
        candidates_added=len(
            {c["target"] for c in merged["candidates"]}
            - {c["target"] for c in original["candidates"]}
        ),
        candidate_count=len(merged["candidates"]),
        needs_revalidation=sum(
            "evidence-needs-revalidation" in c["review_flags"]
            for c in merged["candidates"]
        ),
    )
    return additions


def write_run_summary(root: Path, metrics: dict[str, Any]) -> None:
    """Keep operational status outside the deterministic published snapshot."""
    write_json_atomic(root / ".private" / "discovery-run.json", metrics)
    lines = [
        "### Package discovery",
        "",
        f"Status: **{metrics.get('status', 'failed')}**",
        "",
        "| Measurement | Result |",
        "| --- | --- |",
    ]
    for key in (
        "queries_total",
        "queries_completed",
        "queries_failed",
        "files_retrieved",
        "files_failed",
        "extraction_failures",
        "candidates_added",
        "candidate_count",
        "evidence_added",
        "needs_revalidation",
    ):
        lines.append(f"| {key.replace('_', ' ')} | {metrics.get(key, 'unavailable')} |")
    for key in ("refreshed_sources", "failed_sources"):
        lines.append(
            f"| {key.replace('_', ' ')} | {', '.join(metrics.get(key, [])) or 'none'} |"
        )
    content = "\n".join(lines) + "\n"
    print(content)
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as stream:
            stream.write(content)
