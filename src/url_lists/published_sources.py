"""Deterministic collectors for public registry and mirror catalogs."""

from __future__ import annotations

import csv
from dataclasses import dataclass
import hashlib
from html.parser import HTMLParser
import io
import json
import os
import re
import sys
import xml.etree.ElementTree as ElementTree
from typing import Any, Callable, Iterable
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .normalize import TargetError, normalize_target


MAX_SOURCE_BYTES = 2_000_000
PUBLISHED_SOURCE_HOSTS = frozenset(
    {
        "api.gentoo.org",
        "archlinux.org",
        "cran.r-project.org",
        "launchpad.net",
        "mirror-master.debian.org",
        "mirrors.almalinux.org",
        "mirrors.alpinelinux.org",
        "mirrors.centos.org",
        "mirrors.cernet.edu.cn",
        "mirrors.fedoraproject.org",
        "mirrors.opensuse.org",
        "mirrors.rockylinux.org",
        "packages.ecosyste.ms",
        "raw.githubusercontent.com",
    }
)
ECOSYSTEM_CATEGORIES = {
    "actions": "multi_ecosystem",
    "adelie": "linux_packages",
    "alpine": "linux_packages",
    "bazel": "multi_ecosystem",
    "bioconductor": "r",
    "bower": "javascript",
    "cargo": "rust",
    "carthage": "swift",
    "clojars": "jvm",
    "cocoapods": "swift",
    "composer": "php",
    "conan": "cpp",
    "conda": "python",
    "cpan": "multi_ecosystem",
    "cran": "r",
    "ctan": "multi_ecosystem",
    "debian": "linux_packages",
    "deno": "javascript",
    "docker": "containers",
    "elm": "multi_ecosystem",
    "gem": "ruby",
    "gentoo": "linux_packages",
    "githubactions": "multi_ecosystem",
    "golang": "go",
    "guix": "linux_packages",
    "hackage": "haskell",
    "helm": "containers",
    "hex": "erlang",
    "huggingface": "ai_models",
    "julia": "julia",
    "lean": "multi_ecosystem",
    "maven": "jvm",
    "melpa": "multi_ecosystem",
    "nix": "linux_packages",
    "npm": "javascript",
    "nuget": "dotnet",
    "openvsx": "multi_ecosystem",
    "packagist": "php",
    "postmarketos": "linux_packages",
    "pub": "dart",
    "puppet": "multi_ecosystem",
    "pypi": "python",
    "racket": "multi_ecosystem",
    "rubygems": "ruby",
    "spack": "multi_ecosystem",
    "swift": "swift",
    "terraform": "multi_ecosystem",
    "ubuntu": "linux_packages",
    "vcpkg": "cpp",
}

ECOSYSTEMS_URL = (
    "https://packages.ecosyste.ms/api/v1/registries?page={page}&per_page=100"
)
MIRRORZ_URL = "https://mirrors.cernet.edu.cn/api/scoring"
CRAN_URL = "https://cran.r-project.org/CRAN_mirrors.csv"

# Mirror directories that each distribution publishes about itself.
ALMALINUX_URL = "https://mirrors.almalinux.org/"
ALPINE_URL = "https://mirrors.alpinelinux.org/mirrors.txt"
ARCH_URL = "https://archlinux.org/mirrors/status/json/"
CENTOS_URL = (
    "https://mirrors.centos.org/mirrorlist"
    "?repo=centos-baseos-10-stream&arch=x86_64&country=global"
)
DEBIAN_URL = "https://mirror-master.debian.org/status/Mirrors.masterlist"
EPEL_URL = (
    "https://mirrors.fedoraproject.org/mirrorlist"
    "?repo=epel-9&arch=x86_64&country=global"
)
FEDORA_URL = (
    "https://mirrors.fedoraproject.org/mirrorlist"
    "?repo=rawhide&arch=x86_64&country=global"
)
GENTOO_URL = "https://api.gentoo.org/mirrors/distfiles.xml"
OPENSUSE_URL = "https://mirrors.opensuse.org/"
ROCKY_URL = (
    "https://mirrors.rockylinux.org/mirrorlist"
    "?arch=x86_64&repo=BaseOS-9&country=global"
)
UBUNTU_URL = "https://launchpad.net/ubuntu/+archivemirrors-rss"
VOID_URL = "https://raw.githubusercontent.com/void-linux/xmirror/master/mirrors.yaml"
_LINE_FEEDS = {
    "alpine": ALPINE_URL,
    "centos": CENTOS_URL,
    "epel": EPEL_URL,
    "fedora": FEDORA_URL,
    "rocky": ROCKY_URL,
}


class PublishedSourceError(RuntimeError):
    """Raised when a published source cannot be fetched or parsed safely."""


@dataclass(frozen=True)
class PublishedCollection:
    observations: list[dict[str, str]]
    successful_query_ids: frozenset[str]
    failed_query_ids: frozenset[str]


def _validate_source_url(url: str) -> None:
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.hostname not in PUBLISHED_SOURCE_HOSTS:
        raise PublishedSourceError(f"refused untrusted published source: {url}")
    if parsed.username is not None or parsed.password is not None:
        raise PublishedSourceError("refused credentials in a published source URL")
    if parsed.port not in {None, 443}:
        raise PublishedSourceError("refused a nonstandard published source port")


def _safe_source_url(url: str) -> str:
    _validate_source_url(url)
    parsed = urlsplit(url)
    authority = parsed.hostname or ""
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


class _PublishedRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        return super().redirect_request(
            request,
            fp,
            code,
            message,
            headers,
            _safe_source_url(new_url),
        )


_OPENER = build_opener(_PublishedRedirectHandler())


def _fetch_bytes(url: str) -> bytes:
    safe_url = _safe_source_url(url)
    request = Request(
        safe_url,
        headers={
            "Accept": "application/json,text/csv,text/plain;q=0.9,*/*;q=0.1",
            "User-Agent": "development-library-url-lists/0.1",
        },
    )
    try:
        with _OPENER.open(request, timeout=30) as response:
            content = response.read(MAX_SOURCE_BYTES + 1)
    except (HTTPError, URLError, TimeoutError, UnicodeError) as error:
        raise PublishedSourceError(
            f"published source request failed for {safe_url}: {type(error).__name__}"
        ) from error
    if len(content) > MAX_SOURCE_BYTES:
        raise PublishedSourceError(f"published source is too large: {safe_url}")
    return content


def _decode_text(content: bytes, source_url: str) -> str:
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise PublishedSourceError(
            f"published source returned non-UTF-8 text: {source_url}"
        ) from error


def _decode_json(content: bytes, source_url: str) -> Any:
    try:
        return json.loads(content)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise PublishedSourceError(
            f"published source returned invalid JSON: {source_url}"
        ) from error


def _record_sha256(*values: str) -> str:
    """Fingerprint stable admission evidence, not volatile whole-feed metadata."""

    return hashlib.sha256("\0".join(values).encode("utf-8")).hexdigest()


def _observation(
    discovered_url: str,
    *,
    category: str,
    source: str,
    source_role: str,
    repository: str,
    extractor: str,
    query_id: str,
    source_path: str,
    source_ecosystem: str | None = None,
) -> dict[str, str]:
    observation = {
        "category": category,
        "discovered_url": discovered_url,
        "source": source,
        "source_kind": "published-list",
        "source_role": source_role,
        "repository": repository,
        "content_sha256": _record_sha256(
            query_id,
            discovered_url,
            category,
            source_ecosystem or "",
        ),
        "extractor": extractor,
        "query_id": query_id,
        "source_path": source_path,
    }
    if source_ecosystem:
        observation["source_ecosystem"] = source_ecosystem
    return observation


def _deduplicate(observations: Iterable[dict[str, str]]) -> list[dict[str, str]]:
    """Keep one deterministic observation per target and published source."""

    selected: dict[tuple[str, str], dict[str, str]] = {}
    for observation in observations:
        try:
            target = normalize_target(
                observation["discovered_url"],
                preserve_path=False,
            )
        except (KeyError, TargetError):
            continue
        identity = (target, observation["query_id"])
        current = selected.get(identity)
        if current is None or observation["discovered_url"].startswith("https://"):
            selected[identity] = observation
    return sorted(
        selected.values(),
        key=lambda item: (
            normalize_target(item["discovered_url"], preserve_path=False),
            item["query_id"],
        ),
    )


def parse_ecosystems_registries(
    payload: Any,
    *,
    source_url: str,
) -> list[dict[str, str]]:
    if not isinstance(payload, list):
        raise PublishedSourceError("ecosyste.ms registry catalog has an unexpected shape")

    observations: list[dict[str, str]] = []
    for record in payload:
        if not isinstance(record, dict):
            continue
        source_ecosystem = record.get("purl_type") or record.get("ecosystem")
        if not isinstance(source_ecosystem, str):
            continue
        category = ECOSYSTEM_CATEGORIES.get(source_ecosystem.lower())
        if category is None:
            continue
        urls = [record.get("url")]
        metadata = record.get("metadata")
        if isinstance(metadata, dict):
            urls.append(metadata.get("api_url"))
        for discovered_url in urls:
            if not isinstance(discovered_url, str) or not discovered_url.startswith(
                ("https://", "http://")
            ):
                continue
            observations.append(
                _observation(
                    discovered_url,
                    category=category,
                    source=source_url,
                    source_role="registry-catalog",
                    repository="ecosyste-ms/packages",
                    extractor="ecosystems-registry-json",
                    query_id="ecosystems-registries",
                    source_path=discovered_url,
                    source_ecosystem=source_ecosystem.lower(),
                )
            )
    return _deduplicate(observations)


def parse_mirrorz_scoring(
    payload: Any,
) -> list[dict[str, str]]:
    rows = payload.get("scores") if isinstance(payload, dict) else payload
    if not isinstance(rows, list):
        raise PublishedSourceError("MirrorZ scoring catalog has an unexpected shape")
    observations = []
    for record in rows:
        hostname = record.get("resolve") if isinstance(record, dict) else None
        if not isinstance(hostname, str) or not hostname.strip():
            continue
        discovered_url = f"https://{hostname.strip().lower()}"
        observations.append(
            _observation(
                discovered_url,
                category="multi_ecosystem",
                source=MIRRORZ_URL,
                source_role="mirror-catalog",
                repository="mirrorz-org/mirrorz-302",
                extractor="mirrorz-scoring-json",
                query_id="mirrorz-public-mirrors",
                source_path=discovered_url,
            )
        )
    return _deduplicate(observations)


def parse_cran_mirrors(text: str) -> list[dict[str, str]]:
    observations = []
    for row in csv.DictReader(io.StringIO(text)):
        discovered_url = row.get("URL")
        if row.get("OK") != "1" or not isinstance(discovered_url, str):
            continue
        observations.append(
            _observation(
                discovered_url,
                category="r",
                source=CRAN_URL,
                source_role="official",
                repository="r-project/cran-mirrors",
                extractor="cran-mirrors-csv",
                query_id="cran-official-mirrors",
                source_path=discovered_url,
                source_ecosystem="cran",
            )
        )
    return _deduplicate(observations)


def _linux_mirrors(
    urls: Iterable[Any],
    *,
    distribution: str,
    source: str,
    extractor: str,
) -> list[dict[str, str]]:
    """Turn a distribution's own mirror URLs into official observations."""

    return _deduplicate(
        _observation(
            url,
            category="linux_mirrors",
            source=source,
            source_role="official",
            repository=f"{distribution}/official-mirrors",
            extractor=extractor,
            query_id=f"{distribution}-official-mirrors",
            source_path=url,
            source_ecosystem=distribution,
        )
        for url in urls
        if isinstance(url, str) and url.startswith(("https://", "http://"))
    )


def parse_mirror_url_lines(
    text: str, *, distribution: str, source: str
) -> list[dict[str, str]]:
    """Read one URL per line, as Alpine and MirrorManager mirrorlists publish."""

    return _linux_mirrors(
        (line.strip() for line in text.splitlines()),
        distribution=distribution,
        source=source,
        extractor="mirror-url-lines",
    )


def parse_arch_mirrors(payload: Any) -> list[dict[str, str]]:
    rows = payload.get("urls") if isinstance(payload, dict) else None
    if not isinstance(rows, list):
        raise PublishedSourceError("Arch mirror status has an unexpected shape")

    def healthy(row: Any) -> bool:
        if not isinstance(row, dict) or row.get("active") is not True:
            return False
        completion, score = row.get("completion_pct"), row.get("score")
        return (
            type(completion) in {int, float}
            and completion >= 0.9
            and type(score) in {int, float}
        )

    return _linux_mirrors(
        (row.get("url") for row in rows if healthy(row)),
        distribution="arch",
        source=ARCH_URL,
        extractor="arch-mirror-status-json",
    )


def parse_debian_masterlist(text: str) -> list[dict[str, str]]:
    urls = []
    for paragraph in text.replace("\r\n", "\n").split("\n\n"):
        fields: dict[str, str] = {}
        for line in paragraph.splitlines():
            key, separator, value = line.partition(":")
            if separator:
                fields[key.strip().lower()] = value.strip()
        site = fields.get("site")
        if not site:
            continue
        for key, path in sorted(fields.items()):
            if path and key.endswith(("-http", "-https")):
                scheme = key.rsplit("-", 1)[-1]
                urls.append(f"{scheme}://{site}/{path.lstrip('/')}")
    return _linux_mirrors(
        urls,
        distribution="debian",
        source=DEBIAN_URL,
        extractor="debian-masterlist",
    )


def _parse_xml(text: str, name: str) -> ElementTree.Element:
    if "<!ENTITY" in text.upper():
        raise PublishedSourceError(f"{name} XML declares entities")
    try:
        return ElementTree.fromstring(text)
    except (ElementTree.ParseError, RecursionError, ValueError) as error:
        raise PublishedSourceError(f"{name} returned invalid XML") from error


def parse_ubuntu_mirrors(text: str) -> list[dict[str, str]]:
    return _linux_mirrors(
        (
            (item.findtext("link") or "").strip()
            for item in _parse_xml(text, "Ubuntu").iter("item")
        ),
        distribution="ubuntu",
        source=UBUNTU_URL,
        extractor="launchpad-mirrors-rss",
    )


def parse_gentoo_mirrors(text: str) -> list[dict[str, str]]:
    return _linux_mirrors(
        ((uri.text or "").strip() for uri in _parse_xml(text, "Gentoo").iter("uri")),
        distribution="gentoo",
        source=GENTOO_URL,
        extractor="gentoo-distfiles-xml",
    )


def parse_void_mirrors(text: str) -> list[dict[str, str]]:
    """Read enabled base URLs without depending on a YAML library."""

    urls = []
    for record in re.split(r"(?m)^- ", text):
        match = re.search(r"(?m)^\s*base_url:\s*[\"']?(?P<url>https?://[^\s\"']+)", record)
        if match and not re.search(r"(?m)^\s*enabled:\s*false\s*$", record):
            urls.append(match.group("url"))
    return _linux_mirrors(
        urls,
        distribution="void",
        source=VOID_URL,
        extractor="void-mirrors-yaml",
    )


class _TableLinkParser(HTMLParser):
    """Collect absolute links inside table cells, ignoring page chrome."""

    def __init__(self) -> None:
        super().__init__()
        self.depth = 0
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "table":
            self.depth += 1
        elif tag == "a" and self.depth:
            href = dict(attrs).get("href")
            if href:
                self.links.append(href.strip())

    def handle_endtag(self, tag: str) -> None:
        if tag == "table" and self.depth:
            self.depth -= 1


def parse_mirror_table(
    text: str, *, distribution: str, source: str, keyword: str, own_domain: str
) -> list[dict[str, str]]:
    """Read a distribution's HTML mirror table.

    These tables also link to each sponsor's ordinary website, so a link counts
    only when its host or path names the distribution being mirrored.
    """

    parser = _TableLinkParser()
    parser.feed(text)
    urls = []
    for link in parser.links:
        try:
            parsed = urlsplit(link)
            hostname = (parsed.hostname or "").lower()
        except ValueError:
            continue
        if hostname == own_domain or hostname.endswith(f".{own_domain}"):
            continue
        if keyword in hostname or keyword in parsed.path.lower():
            urls.append(link)
    return _linux_mirrors(
        urls,
        distribution=distribution,
        source=source,
        extractor="mirror-html-table",
    )


def _collect_json_source(
    url: str,
    parser: Callable[..., list[dict[str, str]]],
    *,
    fetch: Callable[[str], bytes],
) -> list[dict[str, str]]:
    content = fetch(url)
    return parser(_decode_json(content, url))


def _collect_text_source(
    url: str,
    parser: Callable[..., list[dict[str, str]]],
    *,
    fetch: Callable[[str], bytes],
) -> list[dict[str, str]]:
    content = fetch(url)
    return parser(_decode_text(content, url))


def _collect_ecosystems(
    *,
    fetch: Callable[[str], bytes],
) -> list[dict[str, str]]:
    observations: list[dict[str, str]] = []
    for page in range(1, 11):
        source_url = ECOSYSTEMS_URL.format(page=page)
        content = fetch(source_url)
        payload = _decode_json(content, source_url)
        page_observations = parse_ecosystems_registries(
            payload,
            source_url=source_url,
        )
        observations.extend(page_observations)
        if not isinstance(payload, list) or len(payload) < 100:
            break
    else:
        raise PublishedSourceError("ecosyste.ms pagination exceeded the safety limit")
    return _deduplicate(observations)


def _linux_collectors(
    fetch: Callable[[str], bytes],
) -> list[tuple[str, str, int, Callable[[], list[dict[str, str]]]]]:
    """Describe each distribution feed and the fewest records it should hold."""

    def lines(distribution: str) -> Callable[..., list[dict[str, str]]]:
        source = _LINE_FEEDS[distribution]
        return lambda text: parse_mirror_url_lines(
            text, distribution=distribution, source=source
        )

    def table(distribution: str, source: str, keyword: str):
        return lambda text: parse_mirror_table(
            text,
            distribution=distribution,
            source=source,
            keyword=keyword,
            own_domain=f"{distribution}.org",
        )

    text_feeds = (
        ("almalinux", ALMALINUX_URL, 100, table("almalinux", ALMALINUX_URL, "alma")),
        ("alpine", ALPINE_URL, 20, lines("alpine")),
        ("centos", CENTOS_URL, 20, lines("centos")),
        ("debian", DEBIAN_URL, 100, parse_debian_masterlist),
        ("epel", EPEL_URL, 50, lines("epel")),
        ("fedora", FEDORA_URL, 30, lines("fedora")),
        ("gentoo", GENTOO_URL, 20, parse_gentoo_mirrors),
        ("opensuse", OPENSUSE_URL, 30, table("opensuse", OPENSUSE_URL, "suse")),
        ("rocky", ROCKY_URL, 50, lines("rocky")),
        ("ubuntu", UBUNTU_URL, 200, parse_ubuntu_mirrors),
        ("void", VOID_URL, 5, parse_void_mirrors),
    )
    collectors = [
        (
            f"{name} mirrors",
            f"{name}-official-mirrors",
            minimum,
            lambda url=url, parser=parser: _collect_text_source(
                url, parser, fetch=fetch
            ),
        )
        for name, url, minimum, parser in text_feeds
    ]
    collectors.append(
        (
            "arch mirrors",
            "arch-official-mirrors",
            100,
            lambda: _collect_json_source(ARCH_URL, parse_arch_mirrors, fetch=fetch),
        )
    )
    return collectors


def collect_published_sources(
    *,
    fetch: Callable[[str], bytes] = _fetch_bytes,
) -> PublishedCollection:
    """Fetch every configured catalog, preserving partial success explicitly."""

    collectors: tuple[
        tuple[str, str, int, Callable[[], list[dict[str, str]]]], ...
    ] = (
        (
            "ecosyste.ms",
            "ecosystems-registries",
            20,
            lambda: _collect_ecosystems(fetch=fetch),
        ),
        (
            "MirrorZ",
            "mirrorz-public-mirrors",
            5,
            lambda: _collect_json_source(
                MIRRORZ_URL,
                parse_mirrorz_scoring,
                fetch=fetch,
            ),
        ),
        (
            "CRAN",
            "cran-official-mirrors",
            20,
            lambda: _collect_text_source(CRAN_URL, parse_cran_mirrors, fetch=fetch),
        ),
        *_linux_collectors(fetch),
    )
    observations: list[dict[str, str]] = []
    failures: list[str] = []
    successful_query_ids: set[str] = set()
    failed_query_ids: set[str] = set()
    for name, query_id, minimum, collector in collectors:
        try:
            collected = collector()
            if len(collected) < minimum:
                raise PublishedSourceError(
                    f"{name} returned {len(collected)} records; expected at least {minimum}"
                )
            observations.extend(collected)
            successful_query_ids.add(query_id)
            print(f"Published source {name}: {len(collected)} observation(s)")
        except PublishedSourceError as error:
            failures.append(name)
            failed_query_ids.add(query_id)
            safe_error = "".join(
                character if character.isprintable() else "?"
                for character in str(error)
            )[:300]
            message = f"Published source {name} was skipped: {safe_error}"
            if os.environ.get("GITHUB_ACTIONS") == "true":
                encoded = safe_error.replace("%", "%25")
                print(f"::warning title=Published source {name}::{encoded}")
            else:
                print(message, file=sys.stderr)
    if len(failures) == len(collectors):
        raise PublishedSourceError("all published source collectors failed")
    if failures:
        print(
            "Published discovery completed with failed source(s): "
            + ", ".join(failures),
            file=sys.stderr,
        )
    return PublishedCollection(
        observations=_deduplicate(observations),
        successful_query_ids=frozenset(successful_query_ids),
        failed_query_ids=frozenset(failed_query_ids),
    )
