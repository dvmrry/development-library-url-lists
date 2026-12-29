from __future__ import annotations

import socket
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from url_lists import discovery
from url_lists.catalog import load_catalog
from url_lists.discovery import _RetryBudget, _is_covered, rotate_queries
from url_lists.extractors import extract_registry_urls
from url_lists.host_check import _resolves, find_unresolvable
from url_lists.mirror_promotion import has_dedicated_name, promotable_mirrors
from url_lists.published_sources import (
    PublishedSourceError,
    parse_arch_mirrors,
    parse_debian_masterlist,
    parse_gentoo_mirrors,
    parse_mirror_table,
    parse_mirror_url_lines,
    parse_ubuntu_mirrors,
    parse_void_mirrors,
)


def urls(observations: list[dict[str, str]]) -> list[str]:
    return [item["discovered_url"] for item in observations]


class MirrorFeedTests(unittest.TestCase):
    def test_lines_skip_comments_and_prefer_https(self) -> None:
        observations = parse_mirror_url_lines(
            "# repo = epel-9\n"
            "http://mirror.vendor.net/epel/\n"
            "https://mirror.vendor.net/epel/\n"
            "rsync://rsync.vendor.net/epel/\n",
            distribution="epel",
            source="https://mirrors.fedoraproject.org/mirrorlist",
        )
        self.assertEqual(urls(observations), ["https://mirror.vendor.net/epel/"])
        self.assertEqual(observations[0]["category"], "linux_mirrors")
        self.assertEqual(observations[0]["query_id"], "epel-official-mirrors")

    def test_arch_requires_an_active_complete_mirror(self) -> None:
        healthy = {
            "url": "https://healthy.vendor.net/arch/",
            "active": True,
            "completion_pct": 1.0,
            "score": 0.2,
        }
        rows = [
            healthy,
            dict(healthy, url="https://stale.vendor.net/", completion_pct=0.5),
            dict(healthy, url="https://off.vendor.net/", active=False),
            dict(healthy, url="https://boolean.vendor.net/", completion_pct=True),
            dict(healthy, url="rsync://healthy.vendor.net/arch/"),
        ]
        self.assertEqual(
            urls(parse_arch_mirrors({"urls": rows})),
            ["https://healthy.vendor.net/arch/"],
        )
        with self.assertRaises(PublishedSourceError):
            parse_arch_mirrors([])

    def test_debian_requires_an_http_endpoint(self) -> None:
        observations = parse_debian_masterlist(
            "Site: mirror.vendor.net\nArchive-http: /debian/\n\n"
            "Site: rsync-only.vendor.net\nArchive-rsync: debian/\n"
        )
        self.assertEqual(urls(observations), ["http://mirror.vendor.net/debian/"])

    def test_xml_feeds_read_their_own_url_fields(self) -> None:
        self.assertEqual(
            urls(
                parse_ubuntu_mirrors(
                    "<rss><channel><link>https://launchpad.net/</link><item>"
                    "<link>https://mirror.vendor.net/ubuntu/</link>"
                    "</item></channel></rss>"
                )
            ),
            ["https://mirror.vendor.net/ubuntu/"],
        )
        self.assertEqual(
            urls(
                parse_gentoo_mirrors(
                    '<mirrors><mirrorgroup><mirror><uri protocol="https">'
                    "https://gentoo.vendor.net/</uri></mirror></mirrorgroup></mirrors>"
                )
            ),
            ["https://gentoo.vendor.net/"],
        )

    def test_xml_feeds_reject_entities_and_malformed_documents(self) -> None:
        for document in ('<!DOCTYPE x [<!ENTITY a "b">]><x/>', "<rss>"):
            with self.subTest(document=document):
                with self.assertRaises(PublishedSourceError):
                    parse_ubuntu_mirrors(document)

    def test_void_skips_disabled_mirrors(self) -> None:
        text = (
            "- base_url: https://repo-a.vendor.net/\n  enabled: true\n"
            "- base_url: https://repo-b.vendor.net/\n  enabled: false\n"
        )
        self.assertEqual(urls(parse_void_mirrors(text)), ["https://repo-a.vendor.net/"])

    def test_html_table_ignores_sponsor_and_own_site_links(self) -> None:
        text = """
        <a href="https://outside.vendor.net/almalinux/">navigation</a>
        <table><tr>
          <td><a href="https://www.sponsor.net/">Sponsor</a></td>
          <td><a href="https://mirror.vendor.net/almalinux/">HTTPS</a></td>
          <td><a href="https://mirrors.almalinux.org/isos/">ISOs</a></td>
        </tr></table>
        """
        observations = parse_mirror_table(
            text,
            distribution="almalinux",
            source="https://mirrors.almalinux.org/",
            keyword="alma",
            own_domain="almalinux.org",
        )
        self.assertEqual(urls(observations), ["https://mirror.vendor.net/almalinux/"])


class LinuxExtractorTests(unittest.TestCase):
    def check(self, extractor: str, text: str, expected: list[str]) -> None:
        self.assertEqual(extract_registry_urls(text, extractor), expected)

    def test_apt_reads_one_line_deb822_and_dockerfile_entries(self) -> None:
        self.check(
            "apt-sources",
            "# deb https://disabled.vendor.net/ stable main\n"
            "deb [arch=amd64 signed-by=/k.asc] https://one.vendor.net/apt stable main\n"
            "URIs: https://two.vendor.net/ubuntu https://three.vendor.net/ubuntu\n"
            'RUN echo "deb https://four.vendor.net/deb stable main" > /etc/apt/x.list\n'
            "Homepage: https://www.vendor.net/deb\n",
            [
                "https://one.vendor.net/apt",
                "https://two.vendor.net/ubuntu",
                "https://three.vendor.net/ubuntu",
                "https://four.vendor.net/deb",
            ],
        )

    def test_yum_ignores_key_and_name_fields(self) -> None:
        self.check(
            "yum-repo",
            "[x]\nname=https://www.vendor.net/\n"
            "baseurl=https://rpm.vendor.net/el9\n"
            "gpgkey=https://keys.vendor.net/key\n"
            "mirrorlist = https://list.vendor.net/?repo=x\n"
            "#baseurl=https://old.vendor.net/\n",
            ["https://rpm.vendor.net/el9", "https://list.vendor.net/?repo=x"],
        )

    def test_pacman_and_apk_formats(self) -> None:
        self.check(
            "pacman-mirrorlist",
            "#Server = https://off.vendor.net/arch\n"
            "Server = https://on.vendor.net/arch/$repo/os/$arch\n",
            ["https://on.vendor.net/arch/$repo/os/$arch"],
        )
        self.check(
            "apk-repositories",
            "https://apk.vendor.net/v3.23/main\n@edge https://edge.vendor.net/main\n"
            "see https://www.vendor.net for details\n",
            ["https://apk.vendor.net/v3.23/main", "https://edge.vendor.net/main"],
        )


class MirrorPromotionTests(unittest.TestCase):
    @staticmethod
    def candidate(target: str, *lists: str, stale: bool = False) -> dict:
        return {
            "target": target,
            "categories": ["linux_mirrors"],
            "sources": [
                {
                    "query_id": name,
                    "source_category": "linux_mirrors",
                    "source_role": "official",
                    **({"needs_revalidation": True} if stale else {}),
                }
                for name in lists
            ],
        }

    def test_only_dedicated_hostnames_qualify(self) -> None:
        for name in ("mirror.vendor.net", "us-mirror2.vendor.net", "ftp.vendor.net"):
            self.assertTrue(has_dedicated_name(name), name)
        for name in ("www.vendor.edu", "www.suse.com", "vendor.net", "archery.vendor.net"):
            self.assertFalse(has_dedicated_name(name), name)

    def test_promotion_needs_current_official_listing(self) -> None:
        selected = promotable_mirrors(
            [
                self.candidate("mirror.one.net", "debian"),
                self.candidate("mirror.two.net", "debian", "arch"),
                self.candidate("mirror.stale.net", "debian", stale=True),
                self.candidate("mirror.port.net:8080", "debian"),
                self.candidate("www.vendor.net", "debian", "arch"),
            ]
        )
        self.assertEqual(
            [item["target"] for item in selected], ["mirror.one.net", "mirror.two.net"]
        )
        self.assertEqual(
            len(
                promotable_mirrors(
                    [self.candidate("mirror.one.net", "debian")], minimum_lists=2
                )
            ),
            0,
        )


class HostCheckTests(unittest.TestCase):
    def test_reports_missing_names_and_skips_suffixes_and_retired(self) -> None:
        def entry(target: str, match: str = "exact", status: str = "approved") -> dict:
            return {"target": target, "match": match, "status": status}

        answers = {"gone.vendor.net": False, "busy.vendor.net": None}
        report = find_unresolvable(
            [
                entry("ok.vendor.net"),
                entry("gone.vendor.net/path", "path"),
                entry("busy.vendor.net"),
                entry(".tenant.vendor.net", "suffix"),
                entry("old.vendor.net", status="retired"),
            ],
            resolve=lambda host: answers.get(host, True),
        )
        self.assertEqual(report["missing"], ["gone.vendor.net/path"])
        self.assertEqual(report["unsure"], ["busy.vendor.net"])

    def test_temporary_resolver_failure_is_not_a_missing_name(self) -> None:
        for code, expected in ((socket.EAI_NONAME, False), (socket.EAI_AGAIN, None)):
            with patch("socket.getaddrinfo", side_effect=socket.gaierror(code, "x")):
                self.assertIs(_resolves("host.vendor.net"), expected)


class ThrottleRecoveryTests(unittest.TestCase):
    def test_rotation_reaches_every_query_and_keeps_order(self) -> None:
        queries = [{"id": str(number)} for number in range(20)]
        first = [rotate_queries(queries, week=week)[0]["id"] for week in range(3)]
        self.assertEqual(first, ["0", "8", "16"])
        rotated = rotate_queries(queries, week=1)
        self.assertEqual(sorted(map(str, rotated)), sorted(map(str, queries)))
        self.assertEqual(rotate_queries([], week=1), [])

    def test_cooldown_reopens_a_throttled_host_within_the_budget(self) -> None:
        budget = _RetryBudget(discovery.THROTTLE_COOLDOWN_SECONDS + 1)
        with patch("url_lists.discovery.time.sleep") as sleep:
            self.assertFalse(budget.cool_down("api.github.com"))
            budget.deferred_hosts.add("api.github.com")
            self.assertTrue(budget.cool_down("api.github.com"))
            self.assertNotIn("api.github.com", budget.deferred_hosts)
            budget.deferred_hosts.add("api.github.com")
            self.assertFalse(budget.cool_down("api.github.com"))
        sleep.assert_called_once_with(discovery.THROTTLE_COOLDOWN_SECONDS)


class CuratedScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.entries = load_catalog(ROOT)["entries"]

    def test_requested_hosts_are_covered(self) -> None:
        for host, category in (
            ("huggingface.co", "ai_models"),
            ("hf.co", "ai_models"),
            ("cas-bridge.xethub.hf.co", "ai_models"),
            ("us.aws.cdn.hf.co", "ai_models"),
            ("cdn-lfs.huggingface.co", "ai_models"),
            ("hf-mirror.com", "ai_models"),
            ("www.modelscope.cn", "ai_models"),
            ("registry.ollama.ai", "ai_models"),
            ("deb.debian.org", "linux_packages"),
            ("us.archive.ubuntu.com", "linux_packages"),
            ("dl.fedoraproject.org", "linux_packages"),
            ("download.docker.com", "linux_packages"),
        ):
            with self.subTest(host=host):
                self.assertTrue(_is_covered(host, self.entries, category))

    def test_ordinary_sites_that_share_a_domain_stay_uncovered(self) -> None:
        for host in (
            "www.debian.org",
            "ubuntu.com",
            "nginx.org",
            "cli.github.com",
            "dl.google.com",
            "flathub.org",
            "www.kaggle.com",
            "nvidia.github.io",
            "someone.hf.space",
            "r2.cloudflarestorage.com",
            "core.windows.net",
        ):
            with self.subTest(host=host):
                self.assertFalse(_is_covered(host, self.entries))


if __name__ == "__main__":
    unittest.main()
