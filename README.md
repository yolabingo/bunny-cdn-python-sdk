# bunny-cdn-sdk

[![PyPI](https://img.shields.io/pypi/v/bunny-cdn-sdk)](https://pypi.org/project/bunny-cdn-sdk/)

A typed Python SDK for the [Bunny CDN](https://bunny.net) REST API.

This package does not aim to cover every bunny.net API. It currently focuses on CDN, DNS, storage, Shield, request-log, Partner Portal and basic video-library workflows.

```bash
uv add bunny-cdn-sdk                              # add the SDK to your project
uvx --from 'bunny-cdn-sdk[cli]' bunnycdn --help   # run the bunnycdn CLI without installing
uv tool install 'bunny-cdn-sdk[cli]'              # or install it on your PATH
```

<details>
<summary>Table of contents</summary>

- [Scope](#scope)
- [Quick start](#quick-start)
- [CoreClient](#coreclient)
- [StorageClient](#storageclient)
- [ShieldClient](#shieldclient)
- [PartnerClient](#partnerclient)
- [LoggingClient](#loggingclient)
- [Retry](#retry)
- [Exceptions](#exceptions)
- [CLI](#cli)
- [Requirements](#requirements)

</details>

## Scope

Supported today:

- Core Platform API coverage for pull zones, storage zones, DNS zones, pull zone tags, scoped API keys, purge, regions, countries, statistics, billing, and stream video library CRUD.
- Edge Storage file operations through `StorageClient`: upload, download, list, and delete.
- Shield (WAF, rate limits, access lists, bot detection, event logs, metrics) through `ShieldClient`.
- Partner Portal API (customers, billing, pricing, products, audit logs) through `PartnerClient`.
- Pull zone request logs through `LoggingClient`.
- Load balancers and pull zone edge rules through `CoreClient`.
- Optional CLI for the most common operations (pull zone tags are SDK-only).

Not supported yet:

- Core Platform API resources outside the current clients, including users, account audit logs, search, the legacy `GET /apikey` listing, and affiliate endpoints.
- Product APIs outside Core, Shield, Partner, Logging, and Edge Storage file operations, including Origin Errors, the full Stream API surface beyond video library CRUD, Edge Scripting, and Magic Containers.
- Advanced Storage API capabilities beyond basic file management if Bunny adds endpoints that are not represented by `upload`, `download`, `list`, and `delete`.

If you need an endpoint that exists in the Bunny docs but not in this SDK, that endpoint is currently omitted rather than wrapped behind a partial or unstable abstraction.

## Quick start

```python
from bunny_cdn_sdk import CoreClient, StorageClient

# Core API — pull zones, storage zones, DNS, video libraries
core = CoreClient(api_key="account-api-key")
zones = core.list_pull_zones()  # returns a list directly

# Storage API — file operations
storage = StorageClient(
    zone_name="my-zone",
    password="zone-password",
    region="ny",  # default: falkenstein
)
storage.upload("path/to/file.txt", b"hello")
storage.download("path/to/file.txt")
storage.list("path/")
storage.delete("path/to/file.txt")
```

Results are plain dicts, typed for your editor and type checker with `TypedDict`s generated from Bunny's OpenAPI specs (`bunny_cdn_sdk.models.core`, `.shield`, `.partner`, `.logging`, `.storage`). The types aren't enforced: Bunny's specs don't always match its API, so every key is optional. To see where a response differs from its spec type, enable debug logging:

```python
import logging

logging.basicConfig()
logging.getLogger("bunny_cdn_sdk").setLevel(logging.DEBUG)
```

The CLI does the same with `--debug` (or `BUNNY_DEBUG=1`), logging to stderr.

Debug logging also covers failed requests (`request_failed`: method, URL, status, request and response headers and bodies), network errors (`request_error`) and retries (`request_retry`: attempt, delay, reason). Events are built with [structlog](https://www.structlog.org/) but go through the standard `logging` logger above, so your handlers and levels decide what's shown. Secrets are replaced with `***` before anything is logged: the `AccessKey` header, fields named like keys, passwords, secrets or tokens (`Password`, `ZoneSecurityKey`, …), and such query parameters in URLs.

See [docs/LOGGING.md](docs/LOGGING.md) for every event and its fields, JSON and structlog setups, logging only failures, and catching spec drift in tests.

**For AI coding agents:** this repo includes a Claude skill, [`.claude/skills/bunny-cdn-sdk-logging`](.claude/skills/bunny-cdn-sdk-logging/SKILL.md), that teaches an agent to debug failing Bunny calls with these logs. To use it in your own project, install it with the [GitHub CLI](https://cli.github.com/manual/gh_skill_install) (`gh` 2.90+, `gh skill` is in preview), or copy the folder into your project's `.claude/skills/`:

```bash
gh skill install yolabingo/bunny-cdn-sdk .claude/skills/bunny-cdn-sdk-logging --agent claude-code
```

## CoreClient

```python
core = CoreClient(api_key="...")
```

**Pull Zones**
```python
core.list_pull_zones()
core.get_pull_zone(id)
core.create_pull_zone(**kwargs)
core.update_pull_zone(id, **kwargs)
core.delete_pull_zone(id)
core.purge_pull_zone_cache(id)
core.add_custom_hostname(id, hostname)
core.remove_custom_hostname(id, hostname)
core.add_blocked_ip(id, ip)
core.remove_blocked_ip(id, ip)
core.get_pull_zone_tags(id)
core.add_pull_zone_tags(id, [{"Key": "env", "Value": "prod"}])
core.remove_pull_zone_tags(id, ["env"])
core.list_tagged_pull_zones(key="env")
core.iter_tagged_pull_zones(key="env")  # all pages
```

**Edge Rules**
```python
core.add_or_update_edge_rule(pull_zone_id, **kwargs)
core.delete_edge_rule(pull_zone_id, edge_rule_id)
core.set_edge_rule_enabled(pull_zone_id, edge_rule_id, enabled)
# No list endpoint: read rules from core.get_pull_zone(id)["EdgeRules"]
```

**Load Balancers**
```python
core.list_load_balancers(page=1, count=50)
core.get_load_balancer(id)
core.create_load_balancer(**kwargs)
core.update_load_balancer(id, **kwargs)
core.delete_load_balancer(id)
core.add_origin_group(lb_id, **kwargs)
core.update_origin_group(lb_id, group_id, **kwargs)
core.delete_origin_group(lb_id, group_id)
core.add_origin(lb_id, group_id, **kwargs)
core.update_origin(lb_id, group_id, origin_id, **kwargs)
core.delete_origin(lb_id, group_id, origin_id)
core.get_load_balancer_statistics(id, **kwargs)
core.get_load_balancer_pull_zones(id, **kwargs)
core.get_load_balancer_account_statistics(**kwargs)
core.get_load_balancer_usage(id, **kwargs)
```

**Scoped API Keys**
```python
core.list_scoped_api_keys()
core.iter_scoped_api_keys()  # all pages
core.get_scoped_api_key_permissions()
core.get_scoped_api_key(id)
core.create_scoped_api_key(Name="ci", Permissions=[...])  # Name sent as ci-<8 random a-z0-9>; returns Id and Key (shown once)
core.copy_scoped_api_key(id, Name="ci-2", append_name_hash=False)  # names: a-z, 0-9, -; start alphanumeric
core.delete_scoped_api_key(id)
```

**Storage Zones**
```python
core.list_storage_zones()
core.iter_storage_zones()  # all pages
core.get_storage_zone(id)
core.create_storage_zone(**kwargs)
core.update_storage_zone(id, **kwargs)
core.delete_storage_zone(id)
```

**DNS Zones**
```python
core.list_dns_zones()
core.iter_dns_zones()  # all pages
core.get_dns_zone(id)
core.create_dns_zone(**kwargs)
core.update_dns_zone(id, **kwargs)
core.delete_dns_zone(id)
core.add_dns_record(zone_id, **kwargs)
core.update_dns_record(zone_id, record_id, **kwargs)
core.delete_dns_record(zone_id, record_id)
```

**Video Libraries**
```python
core.list_video_libraries()
core.iter_video_libraries()  # all pages
core.get_video_library(id)
core.create_video_library(**kwargs)
core.update_video_library(id, **kwargs)
core.delete_video_library(id)
```

**Utilities**
```python
core.purge_url(url)
core.get_statistics(**kwargs)
core.get_billing()
core.list_countries()
core.list_regions()
```

**Concurrent batch fetch**
```python
# Fetch specific pull zones concurrently by ID
zones = core.get_pull_zones([123, 456, 789])

# Or iterate through all pull zones across pages
for zone in core.iter_pull_zones():
    print(zone["Name"])
```

## StorageClient

```python
from bunny_cdn_sdk import StorageClient

storage = StorageClient(
    zone_name="my-zone",
    password="zone-password",
    region="falkenstein",  # or: de, ny, la, sg, syd, uk, se, br, jh
)

storage.upload(path: str, data: bytes | BinaryIO, content_type: str | None = None)
storage.download(path: str) -> bytes
storage.delete(path: str)
storage.list(path: str) -> list[StorageObject]
```

## ShieldClient

```python
from bunny_cdn_sdk import ShieldClient

shield = ShieldClient(api_key="account-api-key")
shield.list_shield_zones()  # returns {"data": [...], "page": {...}, "error": ...}
for rule in shield.iter_rate_limits(zone_id):  # iter_* unwraps "data"
    print(rule)
```

Shield methods return the response envelope as-is. Use `iter_*` to get the items directly.

**Shield Zones**
```python
shield.list_shield_zones(page=1, per_page=10)
shield.iter_shield_zones(per_page=100)
shield.get_shield_zone(id)
shield.get_shield_zone_by_pull_zone(pull_zone_id)
shield.create_shield_zone(pull_zone_id, **kwargs)
shield.update_shield_zone(shield_zone_id, **kwargs)
```

**WAF**
```python
shield.list_waf_rules(zone_id)
shield.list_waf_profiles()
shield.get_waf_enums()
shield.get_waf_engine_config()
shield.list_triggered_waf_rules(zone_id)
shield.review_triggered_waf_rule(zone_id, rule_id, action)
shield.list_custom_waf_rules(zone_id, page=1, per_page=10)
shield.iter_custom_waf_rules(zone_id, per_page=100)
shield.get_custom_waf_rule(id)
shield.create_custom_waf_rule(shield_zone_id, **kwargs)
shield.update_custom_waf_rule(id, **kwargs)
shield.delete_custom_waf_rule(id)
```

**Rate Limits**
```python
shield.list_rate_limits(zone_id, page=1, per_page=10)
shield.iter_rate_limits(zone_id, per_page=100)
shield.get_rate_limit(id)
shield.create_rate_limit(shield_zone_id, **kwargs)
shield.update_rate_limit(id, **kwargs)
shield.delete_rate_limit(id)
```

**Access Lists**
```python
shield.list_access_lists(zone_id)
shield.get_access_list(zone_id, id)
shield.create_access_list(zone_id, **kwargs)
shield.update_access_list(zone_id, id, **kwargs)
shield.update_access_list_configuration(zone_id, id, **kwargs)
shield.delete_access_list(zone_id, id)
```

**Bot Detection, Event Logs, Metrics**
```python
shield.get_bot_detection(zone_id)
shield.update_bot_detection(zone_id, **kwargs)
shield.get_event_logs(zone_id, date, continuation_token)  # date is MM-dd-yyyy
shield.search_event_logs(zone_id, **kwargs)
shield.get_metrics_overview(zone_id)
```

## PartnerClient

Bunny has two kinds of API key. Every client except `PartnerClient` takes your **account API key**. `PartnerClient` takes the **partner API key**: the API key of your partner account, found under **API Keys** in that account's settings.

```python
from bunny_cdn_sdk import PartnerClient

partner = PartnerClient(api_key="partner-api-key")
partner.list_customers()
partner.create_customer(
    "jane@example.com", FirstName="Jane"
)  # extra kwargs use the spec's PascalCase names
partner.invite_customer("jane@example.com")
partner.get_customer_overview(customer_user_id)
partner.get_partner_overview()
partner.get_audit_log(customer_user_id, "2026-01-31", resource_type=["PullZone"], limit=100)
for entry in partner.iter_audit_log(customer_user_id, "2026-01-31"):  # all pages
    ...
partner.get_contract()
partner.get_customer_billing(customer_user_id)
partner.download_invoice_pdf(customer_user_id, billing_record_id)  # bytes
partner.get_customer_pricing(customer_user_id)
partner.get_partner_pricing()
partner.list_customer_products(customer_user_id)
partner.set_customer_product(customer_user_id, product_id, enabled=True)
```

## LoggingClient

```python
from bunny_cdn_sdk import LoggingClient

client = LoggingClient(api_key="account-api-key")
for entry in client.iter_logs(pz_id, **{"from": "2026-11-05T00:00:00Z"}, status="5xx"):
    print(entry)
```

**Request Logs**
```python
client.get_logs(pull_zone_id, **params)  # one page: {"data", "pagination", "query"}
client.iter_logs(pull_zone_id, limit=1000, **params)  # yields every entry
```

`from` is a Python keyword, so pass it through `**{"from": ...}`. Logs are kept for 3 days and a `from`/`to` window can span at most 3 days.

## Retry

```python
from bunny_cdn_sdk import CoreClient, RetryTransport
import httpx2

transport = RetryTransport(httpx2.HTTPTransport(), max_retries=5, backoff_base=0.5)
core = CoreClient(api_key="...", client=httpx2.Client(transport=transport))
```

Or via constructor shorthand:

```python
core = CoreClient(api_key="...", max_retries=5, backoff_base=0.5)
```

Retries are off by default. When on, the SDK retries `429 Too Many Requests` (honouring `Retry-After`) and connection failures for any request, and `5xx` errors and timeouts only for GET, HEAD, OPTIONS and DELETE, which are safe to repeat. Uses exponential backoff with jitter.

## Exceptions

```
BunnySDKError
├── BunnyAPIError
│   ├── BunnyAuthenticationError  # 401
│   ├── BunnyNotFoundError        # 404
│   ├── BunnyRateLimitError       # 429
│   └── BunnyServerError          # 5xx
└── BunnyConnectionError
    └── BunnyTimeoutError
```

```python
from bunny_cdn_sdk import BunnyAPIError, BunnyAuthenticationError

try:
    core.get_pull_zone(id=99999)
except BunnyAuthenticationError:
    print("Invalid API key")
except BunnyAPIError as e:
    print(f"API error {e.status_code}: {e}")
```

## CLI

The CLI needs the `[cli]` extra. Run it without installing, with [`uvx`](https://docs.astral.sh/uv/guides/tools/) (it caches the environment, so later runs are fast):

```bash
export BUNNY_API_KEY=...
uvx --from 'bunny-cdn-sdk[cli]' bunnycdn pull-zone list
uvx --from 'bunny-cdn-sdk[cli]@latest' bunnycdn --version   # refresh to the newest release
uvx --from 'bunny-cdn-sdk[cli]==2.8.0' bunnycdn --help      # pin a version (e.g. in CI)
```

Or install it as a tool, so `bunnycdn` is on your PATH:

```bash
uv tool install 'bunny-cdn-sdk[cli]'
bunnycdn pull-zone list
uv tool upgrade bunny-cdn-sdk      # update later
uv tool uninstall bunny-cdn-sdk
```

```
bunnycdn --api-key ACCOUNT_KEY COMMAND
bunnycdn --partner-api-key PARTNER_KEY partner COMMAND

CDN:
  pull-zone      Manage pull zones (edge rules under `pull-zone edge-rule`)
  purge          Purge a URL from CDN cache
  stats          CDN statistics per pull zone
  logs           Show CDN request logs for a pull zone
Storage:
  storage-zone   Manage storage zones
  storage        Upload, download, list, delete files
DNS & Load Balancing:
  dns-zone       Manage DNS zones
  load-balancer  Manage load balancers, origin groups and origins
Stream:
  video-library  Manage video libraries
Security:
  shield         Shield zones, WAF, rate limits, access lists, bot detection, event logs, metrics
Account:
  billing        Account billing summary
  api-key        Scoped API keys: list, permissions, create, copy, delete
Partner (uses --partner-api-key):
  partner        Partner Portal: customers, billing, invoices, pricing, audit logs, products
CLI LLM Tools:
  schema         Every command, option and env var as JSON (for scripts and AI agents)
  docs           The full command reference as Markdown (also in docs/CLI.md)
```

Partner Portal commands need the **partner API key** (`--partner-api-key` / `BUNNY_PARTNER_API_KEY`). If it isn't set they fall back to the account key (`BUNNY_API_KEY`), which only works when that key belongs to the partner account:

```
bunnycdn partner overview | contract | pricing
bunnycdn partner customer list
bunnycdn partner customer get ID
bunnycdn partner customer create EMAIL [--first-name --last-name --country --billing-email --company-name --company-vat-number --internal-notes]
bunnycdn partner customer invite EMAIL
bunnycdn partner customer billing ID
bunnycdn partner customer invoice ID BILLING_RECORD_ID [-o PATH]   # default invoice-<id>.pdf; '-' = stdout
bunnycdn partner customer pricing ID
bunnycdn partner customer audit ID DATE [--product --resource-type --resource-id --actor-id] [--order Ascending|Descending] [--limit N] [--all]
bunnycdn partner customer product list ID
bunnycdn partner customer product enable|disable ID PRODUCT   # cdn, database (bunny-db), dns, magic-containers, optimizer, scripting (edge-scripting), shield, storage, stream, or 1-9
```

Auth via env vars (recommended):

```bash
export BUNNY_API_KEY=your-account-api-key          # every command except `partner`
export BUNNY_PARTNER_API_KEY=your-partner-api-key  # `partner` commands only; falls back to BUNNY_API_KEY
export BUNNY_STORAGE_KEY=your-storage-password
export BUNNY_STORAGE_ZONE=your-zone-name
export BUNNY_STORAGE_REGION=falkenstein

bunnycdn pull-zone list
bunnycdn storage list path/
bunnycdn --output-format json pull-zone list       # JSON on stdout
bunnycdn --output-format jsonl pull-zone list      # JSON Lines on stdout: one zone per line
bunnycdn --output-format json-file pull-zone list  # JSON in a new temp file; prints its path
bunnycdn --output-format json-file --output-file zones.json pull-zone list  # JSON in zones.json; prints its path
```

### AI agents

For agents, the CLI works like an MCP server called through the shell: `bunnycdn schema` lists every command and its parameters as JSON, `--output-format json` returns JSON, and errors come back as one JSON line on stderr with a `retryable` flag.

The agent skill [`.github/skills/bunnycdn-cli`](.github/skills/bunnycdn-cli/SKILL.md), in the open [Agent Skills](https://agentskills.io/specification) `SKILL.md` format, teaches an agent to use the CLI: command discovery, credentials, JSON output and errors, and running destructive commands safely. GitHub Copilot and VS Code read it from `.github/skills/`, and Claude Code through the `.claude/skills/bunnycdn-cli` symlink. To use it in another project, install it with the [GitHub CLI](https://cli.github.com/manual/gh_skill_install) (`gh` 2.90+; `gh skill` is in preview):

```bash
gh skill install yolabingo/bunny-cdn-sdk .github/skills/bunnycdn-cli                       # GitHub Copilot (default agent)
gh skill install yolabingo/bunny-cdn-sdk .github/skills/bunnycdn-cli --agent claude-code   # or codex, cursor, gemini-cli, ...
gh skill install yolabingo/bunny-cdn-sdk .github/skills/bunnycdn-cli@vX.Y.Z --scope user   # pin a release tag; install for your user
gh skill update                                                                                    # later: pull newer versions
```

Without a version, `gh` would use the latest GitHub Release. This repo publishes git tags but no GitHub Releases, so `gh` installs from `main`, which may be ahead of PyPI. To match your installed CLI, pin its tag: `@v` plus the version `bunnycdn --version` prints. Releases after v2.9.0 include the skill. Or copy the `bunnycdn-cli` folder into the project's skills folder (`.github/skills/`, `.claude/skills/` or `.agents/skills/`). [`llms.txt`](llms.txt) gives agents an index of the docs.

### Scripts and other machine use

The CLI uses [Rich](https://github.com/Textualize/rich) for tables, colours and boxed help. For scripts, CI and other programs:

- **Dates:** `--from`/`--to` (and other date inputs) take `YYYY-MM-DD`, an ISO timestamp (`2026-11-16T08:00Z`; no zone means UTC), or a relative time: `now`, `today`, `yesterday`, `30m`, `24h`, `7d`, `2w`. Defaults: `stats` and `load-balancer stats`/`pull-zones`/`account-stats` cover the last 7 days through today; `logs` covers the last 24 hours (logs are kept for 3 days, and a query spans at most 3 days).
- **Help:** commands whose input format isn't obvious (`--set KEY=VALUE`, DNS records, storage paths, …) end their `--help` with examples.
- **Debugging:** `--debug` (or `BUNNY_DEBUG=1`) logs SDK debug output to stderr, secrets redacted: failed requests with their headers and bodies, retries, and API responses that differ from Bunny's spec.
- **DNS records:** `record add` and `record update` take the type by name (`--type AAAA`) and check that A/AAAA values are valid IPv4/IPv6 addresses before calling the API.
- **Data:** pass `--output-format` before the command (or set `BUNNY_OUTPUT_FORMAT`):
  - `human` (default): Rich tables and text.
  - `json`: plain JSON on stdout.
  - `jsonl`: [JSON Lines](https://jsonlines.org/) on stdout: each item of a list on its own line as compact JSON; a single object is one line.
  - `json-file`: JSON written to the file named by `--output-file PATH`, which is created or overwritten and must end in `.json`. Without `--output-file`, or with an empty one or `TEMPFILE`, it goes to a new, uniquely named file in the system temp directory (Python `tempfile`), for example `bunnycdn-partner-customer-list-k3j9x2.json`; the name uses the command's sub-command words, never argument values, so IDs and emails don't appear in file listings, and these files aren't deleted automatically. Either way only the path is printed on stdout. `--output-file` with any other format is a usage error.

  Errors and progress notes go to stderr; failures exit non-zero.
- **Errors:** with `json`, `jsonl` or `json-file`, a failure prints one JSON line to stderr and exits 1:
  `{"error": {"code": "rate_limited", "message": "Rate limited. Try again later.", "status": 429, "retryable": true}}`.
  Codes: `authentication_failed`, `not_found`, `rate_limited`, `server_error`, `api_error`, `timeout`, `connection_error`, `sdk_error`, `invalid_argument`, `missing_api_key`, `missing_storage_auth`, `output_error` (`json-file` could not be written). `retryable` is true only for rate limits, 5xx errors, timeouts and connection errors. Bad usage (unknown option, invalid value) still exits 2 with plain text.
- **Colour:** set `NO_COLOR=1` (or `TERM=dumb`) to drop ANSI colour codes. Rich also drops them on its own when stdout isn't a terminal.
- **Help:** set `BUNNY_PLAIN_HELP=1` for plain-text `--help`, without boxes. Usage errors keep their box.
- **Discovery:** `bunnycdn schema` prints every command with its arguments, options, types, choices, defaults and env vars as JSON (`schema_version` marks the format). An AI agent can read it once instead of walking `--help` page by page. Every `--help` ends with a footer pointing here.

```bash
export NO_COLOR=1 BUNNY_PLAIN_HELP=1
bunnycdn --output-format json partner customer list | jq -r '.[].Email'
jq . "$(bunnycdn --output-format json-file partner customer list)"
bunnycdn schema | jq -r '.commands[].command'   # every command
```

## Requirements

- Python 3.12+
- [httpx2](https://www.python-httpx2.org/)
- [structlog](https://www.structlog.org/) (debug logging; it never configures structlog globally)

CLI requirements are optional:

- Install with `uv tool install 'bunny-cdn-sdk[cli]'` (or `uv add 'bunny-cdn-sdk[cli]'` inside a project)
- CLI dependencies: [`cyclopts`](https://cyclopts.readthedocs.io/) and [`rich`](https://rich.readthedocs.io/)
