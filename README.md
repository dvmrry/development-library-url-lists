# Development Library URL Lists

[![Validate](https://github.com/dvmrry/development-library-url-lists/actions/workflows/validate.yml/badge.svg)](https://github.com/dvmrry/development-library-url-lists/actions/workflows/validate.yml)

Evidence-backed lists of public package repositories, Linux distribution
repositories, AI model hubs, their mirrors, hosted registry providers, and
artifact-distribution endpoints.

The intended control is simple: developer endpoints are denied for normal
clients, while an internal Artifactory instance is the only system permitted to
retrieve and scan external packages. This repository maintains the reference
data; it does not connect to or change a Zscaler tenant.

## Outputs

Generated files live in `dist/`:

- `all.txt` contains every approved target.
- One plain-text file is published for each ecosystem, including Python,
  JavaScript, JVM, .NET, Rust, Go, PHP, Ruby, C/C++, Dart, Erlang/Elixir,
  Haskell, R, Julia, Swift, containers, and multi-ecosystem providers.
- `linux-packages.txt` holds distribution-run and vendor apt, yum, zypper, apk,
  pacman, Nix, Flatpak, and Snap repositories. `linux-mirrors.txt` holds the
  third-party mirrors that distributions list themselves. They are separate so
  either can be enforced alone; both are part of `all.txt`.
- `ai-models.txt` holds model hubs such as Hugging Face (`huggingface.co`,
  `hf.co`, and their download hosts), ModelScope, Ollama, and NVIDIA NGC, their
  mirrors, and hosts that publish weights directly. Inference APIs and chat
  products are out of scope unless they share the hub's hostname.
- `catalog.json` retains category, match type, status, kind, and evidence.
- `manifest.json` and `SHA256SUMS` provide counts and integrity hashes.
- `reviews/pending/domains.txt` and `queue.json` provide a minimal handoff for
  private Cloudflare and Zscaler review without publishing either vendor's
  response data.
- [`reviews/pending/README.md`](reviews/pending/README.md) provides evidence
  links, a 20-target ecosystem-balanced review batch, and decision commands.

Targets are lowercase and scheme-free. A leading period represents a provider
suffix, for example `.jfrog.io`. Asterisks are never emitted.

## Automated discovery

The daily GitHub Actions job uses only Python's standard library and the
repository's built-in `GITHUB_TOKEN`. It:

1. Searches public code for package-manager settings across npm, Yarn, pnpm,
   pip, uv, Poetry, PDM, Pipenv, Conda, Maven, Gradle, sbt, NuGet, MSBuild,
   Paket, Cargo, Go, Composer, RubyGems, Conan, Dart, Hex, Haskell, R, Julia,
   CocoaPods, Swift registries, OCI mirrors, apt, yum, pacman, and apk
   sources, and Hugging Face endpoint overrides.
2. Reads default repositories from the official Package-URL definitions.
3. Reads published registry and mirror catalogs from ecosyste.ms, MirrorZ,
   and CRAN, plus the official mirror directories of AlmaLinux, Alpine, Arch,
   CentOS Stream, Debian, EPEL, Fedora, Gentoo, openSUSE, Rocky Linux, Ubuntu,
   and Void.
4. Parses only package-manager-specific configuration fields and normalizes
   their public hostnames.
5. Removes private/test/shared infrastructure, obvious documentation and
   placeholder targets, and targets already covered by the curated catalog.
6. Records extractor, source path, source role, ecosystem, and content hash provenance in
   `data/candidates.json`, then scores independent, non-identical configuration
   evidence.
7. Exports a minimal queue for a private Cloudflare/Zscaler pass and optionally
   asks one configured LLM for suggestion-only coverage gaps.
8. Looks up every approved host in DNS and reports names that no longer exist
   in the run summary. It never contacts the hosts or edits the catalog.
9. Tests the result and opens or updates an automation pull request.

A manual run on any other branch is a dry run: it prints what it found and
leaves the automation pull request alone.

Collectors contact only the fixed source hosts documented in
[`docs/data-sources.md`](docs/data-sources.md). Discovered URLs are parsed but
never fetched, so a malicious public config or catalog record cannot turn the
workflow into an SSRF primitive.

GitHub code search throttles routinely, so a rate-limited or transient request
is retried with the server's `Retry-After` or rate-limit reset interval under a whole-run wait
budget, and a query that still cannot complete is skipped with a warning rather
than discarding the evidence every other query gathered. GitHub often
refuses code search from hosted runners after a handful of requests, or before
the first, so each daily run tries eight queries and every query comes round
about once a week. An
optional `DISCOVERY_GITHUB_TOKEN` repository secret, holding a read-only token
for public repositories, makes the search use that token's own quota.
Deterministic rejections such as a malformed query are never retried. A run in which every
query fails raises instead of reporting an empty result, so a total outage
cannot be mistaken for a clean run that found nothing. Independent published
sources can still complete during a GitHub outage. The Actions summary labels
partial runs and reports query, retrieval, evidence, and candidate counts.

An infrequent, out-of-band BigQuery seed can extend coverage past that ceiling;
its freshness check, scan-cost procedure, and import contract are documented in
[`docs/bigquery-seed.md`](docs/bigquery-seed.md).

Every search query names a deterministic extractor for its actual format, such
as a Maven XML path, Cargo TOML field, or Docker JSON key. Generic line-wide
URL matching is rejected by validation. Documentation, examples, and tests may
preserve useful evidence but cannot raise confidence by repetition. A discovery
rules fingerprint marks retained evidence for revalidation after extraction or
filtering logic changes. Stale evidence cannot raise confidence; a fresh source
observation clears its flag. Offline seed evidence stays available for replay
or explicit review instead of being lost. Current exclusion and rejection
rules still remove ineligible targets.

## Approval model

Discovery never edits a published block list directly. A candidate needs human
review. Promote a real repository:

~~~console
python scripts/promote.py mirror.example.org --category python
~~~

Reject an unrelated or placeholder host so future runs keep it suppressed:

~~~console
python scripts/reject.py docs.example.org --reason "documentation site"
~~~

Promotion records the discovery evidence, removes the review candidate, and
regenerates `dist/` and `reviews/pending/`. Rejection preserves its evidence and rationale in
`data/rejections.json`. Deterministic flags identify documentation-like,
placeholder-like, nonstandard-port, retired-service, and non-configuration-only
candidates to speed up review.

Already approved hosts can generate suggestions for additional ecosystems.
Use `promote.py TARGET --extend --category CATEGORY` after reviewing an exact
host's new category evidence. Promotion of stale evidence also requires a
`--review-note` explaining the evidence and blocking scope you reviewed.
See [the review workflow and offline traffic comparison](docs/review-workflow.md).

Distribution mirrors can be reviewed in bulk. A mirror qualifies when a
distribution's own directory lists it and its hostname is dedicated to
mirroring, such as `mirror.` or `ftp.`; hosts that double as an organization's
website stay in the queue:

~~~console
python scripts/promote_mirrors.py --check-dns
python scripts/promote_mirrors.py --check-dns --apply
~~~

Published entries are never removed automatically; a retired
endpoint remains in the evidence catalog with status `retired`.

This intentionally favors false negatives in published policy over silently
blocking an unrelated hostname because it appeared in an untrusted config.

## Optional LLM review

The recommended workflow is deterministic CI plus an on-demand, evidence-backed
review of the balanced candidate batch in Codex. Leave `LLM_REVIEW_PROVIDER`
unset or set it to `disabled`; neither discovery nor the review queue needs a
model API key. See [the review handoff](docs/review-workflow.md#codex-review-handoff).

An opt-in pre-PR reviewer supports OpenAI, Anthropic, Gemini, and DeepSeek. It
receives a compact inventory, returns strictly validated suggestions, and writes
`reviews/llm/latest.json` plus a human-readable Markdown report into the
automation PR. It never edits the catalog, promotes a candidate, fetches a
suggested URL, or changes a Zscaler rule.

The feature is off unless a repository variable selects a provider and the
matching API-key secret is present. Provider failures do not stop deterministic
discovery. Every suggested evidence link is marked unverified. See
[the setup, provider comparison, and review contract](docs/llm-review.md).

## Optional Cloudflare enrichment

Cloudflare Domain Intelligence adds a second opinion about each candidate's
application, content categories, inherited categories, risk score, and risk
types. It is enrichment evidence only and cannot promote, reject, or edit a
target.

The public workflow deliberately does **not** publish Cloudflare responses.
Cloudflare's current Cloudforce One terms restrict third-party disclosure of
API-delivered threat intelligence, while public redistribution rights for the
ordinary Domain Intelligence response are not explicit. The repository
therefore writes `reviews/pending/domains.txt` and
`reviews/pending/queue.json`, which can feed a private runner or a local work
device. Detailed Cloudflare results are cached only beneath the gitignored
`.private/` directory.

For that private execution, create a least-privilege custom API token with
`Account > Intel > Read`, scoped to the intended account, and expose:

- `CLOUDFLARE_API_TOKEN` as a secret;
- `CLOUDFLARE_ACCOUNT_ID` as a variable.

The helper uses the bulk endpoint in groups of at most 20, disables ranking,
caps itself at 20 API calls per run, and caches results for 90 days. Successful
batches are retained even if a later batch fails.

For credential and response-shape verification, the discovery workflow also
offers a manual `cloudflare_smoke` mode. Run it against a non-default branch;
it restores the open automation PR's candidate file, makes exactly one bulk
request, prints only aggregate counts, and uploads no Cloudflare artifact.
Scheduled and ordinary manual discovery runs never invoke this mode.

Free, Pro, and Business accounts currently receive 100 Security Intelligence
API calls per month. The call cap and private cache are designed around that
budget. Cloudflare setup, terms, and API references are listed in
[`docs/data-sources.md`](docs/data-sources.md).

## Local verification

Python 3.11 or later is sufficient. There are no runtime dependencies.

~~~console
python scripts/render.py
python -m unittest discover -s tests -v
python scripts/validate.py
~~~

To exercise the network collectors:

~~~console
GITHUB_TOKEN=... python scripts/update.py --network
~~~

Without `--query-batch`, this runs every search at once.

On PowerShell:

~~~powershell
$env:GITHUB_TOKEN = "..."
python scripts/update.py --network
~~~

To run Cloudflare enrichment on a private runner or locally, set
`CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`, then run:

~~~console
python scripts/enrich_cloudflare.py --max-calls 20 --stale-days 90
~~~

## Cost

The spike requires no paid service:

- public-repository GitHub Actions usage;
- GitHub's authenticated API through the workflow token;
- official Package-URL data;
- public registry and mirror catalogs;
- Python's standard library.

Private Cloudflare enrichment requires an account and API token but is designed
around the ordinary account quota. The optional LLM review is disabled by
default. If enabled, provider usage follows that provider's API pricing or
free-tier terms. Neither enrichment provider is the authority that promotes or
removes a network-policy target.

## Limits

No public feed can enumerate private or unindexed mirrors completely. GitHub
search is ranked and rate-limited, shared cloud hostnames require path-aware
judgment, and provider endpoints can be tenant-generated. Treat these lists as
a maintained input to defense in depth, not as proof of complete coverage.

Before enforcing them, compare the lists with current build traffic and verify
that the internal artifact service has every required upstream endpoint.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Each curated addition needs a category,
match mode, endpoint kind, and at least one public evidence URL.

The repository code is MIT licensed. Source-derived data retains any applicable
upstream terms and attribution; see [`docs/data-sources.md`](docs/data-sources.md).
