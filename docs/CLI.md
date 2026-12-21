# bunnycdn

Bunny CDN management CLI.

## Table of Contents

- [`pull-zone`](#bunnycdn-pull-zone)
    - [`list`](#bunnycdn-pull-zone-list)
    - [`get`](#bunnycdn-pull-zone-get)
    - [`create`](#bunnycdn-pull-zone-create)
    - [`delete`](#bunnycdn-pull-zone-delete)
    - [`purge`](#bunnycdn-pull-zone-purge)
    - [`update`](#bunnycdn-pull-zone-update)
    - [`edge-rule`](#bunnycdn-pull-zone-edge-rule)
        - [`list`](#bunnycdn-pull-zone-edge-rule-list)
        - [`set`](#bunnycdn-pull-zone-edge-rule-set)
        - [`delete`](#bunnycdn-pull-zone-edge-rule-delete)
        - [`enable`](#bunnycdn-pull-zone-edge-rule-enable)
        - [`disable`](#bunnycdn-pull-zone-edge-rule-disable)
- [`logs`](#bunnycdn-logs)
- [`storage-zone`](#bunnycdn-storage-zone)
    - [`list`](#bunnycdn-storage-zone-list)
    - [`get`](#bunnycdn-storage-zone-get)
    - [`create`](#bunnycdn-storage-zone-create)
    - [`delete`](#bunnycdn-storage-zone-delete)
    - [`update`](#bunnycdn-storage-zone-update)
- [`storage`](#bunnycdn-storage)
    - [`list`](#bunnycdn-storage-list)
    - [`upload`](#bunnycdn-storage-upload)
    - [`download`](#bunnycdn-storage-download)
    - [`delete`](#bunnycdn-storage-delete)
- [`dns-zone`](#bunnycdn-dns-zone)
    - [`record`](#bunnycdn-dns-zone-record)
        - [`add`](#bunnycdn-dns-zone-record-add)
        - [`list`](#bunnycdn-dns-zone-record-list)
        - [`update`](#bunnycdn-dns-zone-record-update)
        - [`delete`](#bunnycdn-dns-zone-record-delete)
    - [`list`](#bunnycdn-dns-zone-list)
    - [`get`](#bunnycdn-dns-zone-get)
    - [`create`](#bunnycdn-dns-zone-create)
    - [`delete`](#bunnycdn-dns-zone-delete)
- [`load-balancer`](#bunnycdn-load-balancer)
    - [`origin-group`](#bunnycdn-load-balancer-origin-group)
        - [`add`](#bunnycdn-load-balancer-origin-group-add)
        - [`update`](#bunnycdn-load-balancer-origin-group-update)
        - [`delete`](#bunnycdn-load-balancer-origin-group-delete)
    - [`origin`](#bunnycdn-load-balancer-origin)
        - [`add`](#bunnycdn-load-balancer-origin-add)
        - [`update`](#bunnycdn-load-balancer-origin-update)
        - [`delete`](#bunnycdn-load-balancer-origin-delete)
    - [`list`](#bunnycdn-load-balancer-list)
    - [`get`](#bunnycdn-load-balancer-get)
    - [`create`](#bunnycdn-load-balancer-create)
    - [`update`](#bunnycdn-load-balancer-update)
    - [`delete`](#bunnycdn-load-balancer-delete)
    - [`stats`](#bunnycdn-load-balancer-stats)
    - [`pull-zones`](#bunnycdn-load-balancer-pull-zones)
    - [`account-stats`](#bunnycdn-load-balancer-account-stats)
    - [`usage`](#bunnycdn-load-balancer-usage)
- [`video-library`](#bunnycdn-video-library)
    - [`list`](#bunnycdn-video-library-list)
    - [`get`](#bunnycdn-video-library-get)
    - [`create`](#bunnycdn-video-library-create)
    - [`delete`](#bunnycdn-video-library-delete)
    - [`update`](#bunnycdn-video-library-update)
- [`shield`](#bunnycdn-shield)
    - [`zone`](#bunnycdn-shield-zone)
        - [`list`](#bunnycdn-shield-zone-list)
        - [`get`](#bunnycdn-shield-zone-get)
        - [`get-by-pull-zone`](#bunnycdn-shield-zone-get-by-pull-zone)
        - [`create`](#bunnycdn-shield-zone-create)
        - [`update`](#bunnycdn-shield-zone-update)
    - [`waf`](#bunnycdn-shield-waf)
        - [`custom-rule`](#bunnycdn-shield-waf-custom-rule)
            - [`list`](#bunnycdn-shield-waf-custom-rule-list)
            - [`get`](#bunnycdn-shield-waf-custom-rule-get)
            - [`create`](#bunnycdn-shield-waf-custom-rule-create)
            - [`update`](#bunnycdn-shield-waf-custom-rule-update)
            - [`delete`](#bunnycdn-shield-waf-custom-rule-delete)
        - [`rules`](#bunnycdn-shield-waf-rules)
        - [`profiles`](#bunnycdn-shield-waf-profiles)
        - [`enums`](#bunnycdn-shield-waf-enums)
        - [`engine-config`](#bunnycdn-shield-waf-engine-config)
        - [`triggered`](#bunnycdn-shield-waf-triggered)
        - [`review`](#bunnycdn-shield-waf-review)
    - [`rate-limit`](#bunnycdn-shield-rate-limit)
        - [`list`](#bunnycdn-shield-rate-limit-list)
        - [`get`](#bunnycdn-shield-rate-limit-get)
        - [`create`](#bunnycdn-shield-rate-limit-create)
        - [`update`](#bunnycdn-shield-rate-limit-update)
        - [`delete`](#bunnycdn-shield-rate-limit-delete)
    - [`access-list`](#bunnycdn-shield-access-list)
        - [`list`](#bunnycdn-shield-access-list-list)
        - [`get`](#bunnycdn-shield-access-list-get)
        - [`create`](#bunnycdn-shield-access-list-create)
        - [`update`](#bunnycdn-shield-access-list-update)
        - [`configure`](#bunnycdn-shield-access-list-configure)
        - [`delete`](#bunnycdn-shield-access-list-delete)
    - [`bot-detection`](#bunnycdn-shield-bot-detection)
        - [`get`](#bunnycdn-shield-bot-detection-get)
        - [`update`](#bunnycdn-shield-bot-detection-update)
    - [`event-log`](#bunnycdn-shield-event-log)
        - [`get`](#bunnycdn-shield-event-log-get)
        - [`search`](#bunnycdn-shield-event-log-search)
    - [`metrics`](#bunnycdn-shield-metrics)
- [`api-key`](#bunnycdn-api-key)
    - [`list`](#bunnycdn-api-key-list)
    - [`get`](#bunnycdn-api-key-get)
    - [`permissions`](#bunnycdn-api-key-permissions)
    - [`create`](#bunnycdn-api-key-create)
    - [`copy`](#bunnycdn-api-key-copy)
    - [`delete`](#bunnycdn-api-key-delete)
- [`partner`](#bunnycdn-partner)
    - [`customer`](#bunnycdn-partner-customer)
        - [`product`](#bunnycdn-partner-customer-product)
            - [`list`](#bunnycdn-partner-customer-product-list)
            - [`enable`](#bunnycdn-partner-customer-product-enable)
            - [`disable`](#bunnycdn-partner-customer-product-disable)
        - [`list`](#bunnycdn-partner-customer-list)
        - [`get`](#bunnycdn-partner-customer-get)
        - [`create`](#bunnycdn-partner-customer-create)
        - [`invite`](#bunnycdn-partner-customer-invite)
        - [`billing`](#bunnycdn-partner-customer-billing)
        - [`invoice`](#bunnycdn-partner-customer-invoice)
        - [`pricing`](#bunnycdn-partner-customer-pricing)
        - [`audit`](#bunnycdn-partner-customer-audit)
    - [`overview`](#bunnycdn-partner-overview)
    - [`contract`](#bunnycdn-partner-contract)
    - [`pricing`](#bunnycdn-partner-pricing)
- [`purge`](#bunnycdn-purge)
- [`stats`](#bunnycdn-stats)
- [`billing`](#bunnycdn-billing)
- [`schema`](#bunnycdn-schema)
- [`docs`](#bunnycdn-docs)

**Global options**:

* `--api-key STR`: Bunny account API key, used by every command except `partner`. *[env: BUNNY_API_KEY]*
* `--partner-api-key STR`: Partner API key, used only by `partner` commands; falls back to --api-key. *[env: BUNNY_PARTNER_API_KEY]*
* `--storage-key STR`: Bunny Storage Zone password. *[env: BUNNY_STORAGE_KEY]*
* `--zone-name STR`: Bunny Storage Zone name. *[env: BUNNY_STORAGE_ZONE]*
* `--region STR`: Storage region: falkenstein, de, ny, la, sg, syd, uk, se, br, jh. *[env: BUNNY_STORAGE_REGION]* *[default: falkenstein]*
* `--output-format CHOICE`: human: tables and text. json: JSON on stdout. jsonl: JSON Lines on stdout, one object per line. json-file: JSON written to --output-file, whose path is printed. With any JSON format, errors are JSON on stderr. *[choices: human, json, jsonl, json-file]* *[env: BUNNY_OUTPUT_FORMAT]* *[default: human]*
* `--output-file STR`: With --output-format json-file: the file to create or overwrite (must end in .json). Empty or TEMPFILE writes a new temp file.
* `--debug`: Log SDK debug output to stderr, including API responses that differ from spec. *[env: BUNNY_DEBUG]*

**CDN**:

* [`logs`](#bunnycdn-logs): Show CDN request logs for a pull zone (kept for 3 days; at most 3 days per query).
* [`pull-zone`](#bunnycdn-pull-zone): Manage Bunny CDN pull zones.
* [`purge`](#bunnycdn-purge): Purge a URL from the CDN cache.
* [`stats`](#bunnycdn-stats): Display CDN statistics per pull zone.

**Storage**:

* [`storage`](#bunnycdn-storage): Manage Bunny CDN storage files.
* [`storage-zone`](#bunnycdn-storage-zone): Manage Bunny CDN storage zones.

**DNS & Load Balancing**:

* [`dns-zone`](#bunnycdn-dns-zone): Manage Bunny CDN DNS zones.
* [`load-balancer`](#bunnycdn-load-balancer): Manage Bunny CDN load balancers.

**Stream**:

* [`video-library`](#bunnycdn-video-library): Manage Bunny CDN video libraries.

**Security**:

* [`shield`](#bunnycdn-shield): Manage Bunny Shield (WAF) zones and rules.

**Account**:

* [`api-key`](#bunnycdn-api-key): Manage scoped API keys (keys limited to permissions, resources, IPs and an expiry).
* [`billing`](#bunnycdn-billing): Display account billing summary.

**Partner (uses --partner-api-key)**:

* [`partner`](#bunnycdn-partner): Partner Portal: customers, billing, pricing. Uses --partner-api-key.

**CLI LLM Tools**:

* [`docs`](#bunnycdn-docs): Print the full command reference as Markdown (also saved as docs/CLI.md).
* [`schema`](#bunnycdn-schema): Print every command, argument, option and env var as JSON (for scripts and AI agents).

## bunnycdn pull-zone

Manage Bunny CDN pull zones.

**Global options**:

* `--api-key STR`: Bunny account API key, used by every command except `partner`. *[env: BUNNY_API_KEY]*
* `--partner-api-key STR`: Partner API key, used only by `partner` commands; falls back to --api-key. *[env: BUNNY_PARTNER_API_KEY]*
* `--storage-key STR`: Bunny Storage Zone password. *[env: BUNNY_STORAGE_KEY]*
* `--zone-name STR`: Bunny Storage Zone name. *[env: BUNNY_STORAGE_ZONE]*
* `--region STR`: Storage region: falkenstein, de, ny, la, sg, syd, uk, se, br, jh. *[env: BUNNY_STORAGE_REGION]* *[default: falkenstein]*
* `--output-format CHOICE`: human: tables and text. json: JSON on stdout. jsonl: JSON Lines on stdout, one object per line. json-file: JSON written to --output-file, whose path is printed. With any JSON format, errors are JSON on stderr. *[choices: human, json, jsonl, json-file]* *[env: BUNNY_OUTPUT_FORMAT]* *[default: human]*
* `--output-file STR`: With --output-format json-file: the file to create or overwrite (must end in .json). Empty or TEMPFILE writes a new temp file.
* `--debug`: Log SDK debug output to stderr, including API responses that differ from spec. *[env: BUNNY_DEBUG]*

### bunnycdn pull-zone list

```console
bunnycdn pull-zone list
```

List all pull zones.

### bunnycdn pull-zone get

```console
bunnycdn pull-zone get ID
```

Get a pull zone by ID.

**Arguments**:

* `ID`: Pull zone ID **[required]**

### bunnycdn pull-zone create

```console
bunnycdn pull-zone create --name STR --origin-url STR
```

Create a new pull zone.

**Parameters**:

* `--name STR`: Pull zone name: lowercase letters, numbers and hyphens; becomes NAME.b-cdn.net **[required]**
* `--origin-url STR`: Origin server URL the zone pulls from, e.g. https://origin.example.com **[required]**

### bunnycdn pull-zone delete

```console
bunnycdn pull-zone delete [OPTIONS] ID
```

Delete a pull zone (prompts for confirmation).

**Arguments**:

* `ID`: Pull zone ID **[required]**

**Parameters**:

* `--yes, -y`: Skip confirmation prompt *[default: False]*

### bunnycdn pull-zone purge

```console
bunnycdn pull-zone purge [OPTIONS] ID
```

Purge cache for a pull zone: everything, or only files with a cache tag.

A full purge counts toward Bunny's stricter prefix purge rate limit
(about 30 per minute); a tag purge counts toward the exact limit
(about 300 per minute). Tag purging is not supported on zones with
Perma-Cache.

**Arguments**:

* `ID`: Pull zone ID **[required]**

**Parameters**:

* `--tag STR..., --empty-tag`: Purge only files with this cache tag; repeat for several tags

### bunnycdn pull-zone update

```console
bunnycdn pull-zone update [OPTIONS] ID
```

Update pull zone fields using --set KEY=VALUE.

Only the fields you pass change; the output lists what differed.

**Arguments**:

* `ID`: Pull zone ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"'

### bunnycdn pull-zone edge-rule

Manage pull zone edge rules.

**Commands**:

* [`delete`](#bunnycdn-pull-zone-edge-rule-delete): Delete an edge rule (prompts for confirmation).
* [`disable`](#bunnycdn-pull-zone-edge-rule-disable): Disable an edge rule.
* [`enable`](#bunnycdn-pull-zone-edge-rule-enable): Enable an edge rule.
* [`list`](#bunnycdn-pull-zone-edge-rule-list): List edge rules of a pull zone.
* [`set`](#bunnycdn-pull-zone-edge-rule-set): Add an edge rule, or update one when --set Guid=... is given.

#### bunnycdn pull-zone edge-rule list

```console
bunnycdn pull-zone edge-rule list PULL_ZONE_ID
```

List edge rules of a pull zone.

**Arguments**:

* `PULL_ZONE_ID`: Pull zone ID **[required]**

#### bunnycdn pull-zone edge-rule set

```console
bunnycdn pull-zone edge-rule set [OPTIONS] PULL_ZONE_ID
```

Add an edge rule, or update one when --set Guid=... is given.

Without Guid a new rule is added; with the Guid of an existing rule
(shown by `edge-rule list`) that rule is updated.

**Arguments**:

* `PULL_ZONE_ID`: Pull zone ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"'

#### bunnycdn pull-zone edge-rule delete

```console
bunnycdn pull-zone edge-rule delete [OPTIONS] PULL_ZONE_ID GUID
```

Delete an edge rule (prompts for confirmation).

**Arguments**:

* `PULL_ZONE_ID`: Pull zone ID **[required]**
* `GUID`: Edge rule GUID **[required]**

**Parameters**:

* `--yes, -y`: Skip confirmation prompt *[default: False]*

#### bunnycdn pull-zone edge-rule enable

```console
bunnycdn pull-zone edge-rule enable PULL_ZONE_ID GUID
```

Enable an edge rule.

**Arguments**:

* `PULL_ZONE_ID`: Pull zone ID **[required]**
* `GUID`: Edge rule GUID **[required]**

#### bunnycdn pull-zone edge-rule disable

```console
bunnycdn pull-zone edge-rule disable PULL_ZONE_ID GUID
```

Disable an edge rule.

**Arguments**:

* `PULL_ZONE_ID`: Pull zone ID **[required]**
* `GUID`: Edge rule GUID **[required]**

## bunnycdn logs

```console
bunnycdn logs [OPTIONS] PULL_ZONE_ID
```

Show CDN request logs for a pull zone (kept for 3 days; at most 3 days per query).

**Arguments**:

* `PULL_ZONE_ID`: Pull zone ID **[required]**

**Parameters**:

* `--from STR`: Start: YYYY-MM-DD, an ISO timestamp, or relative: now, today, yesterday, 30m, 24h, 7d, 2w *[default: 24h]*
* `--to STR`: End: YYYY-MM-DD, an ISO timestamp, or relative: now, today, yesterday, 30m, 24h, 7d, 2w *[default: now]*
* `--status STR`: Comma-separated codes or classes (OR-ed), e.g. 200,404,5xx
* `--cache-status STR`: Cache status, e.g. HIT or MISS
* `--country STR`: Two-letter country code, e.g. US
* `--search STR`: Free-text search
* `--limit INT`: Max rows to show *[default: 100]*
* `--order CHOICE`: By timestamp *[choices: asc, desc]* *[default: desc]*

**Global options**:

* `--api-key STR`: Bunny account API key, used by every command except `partner`. *[env: BUNNY_API_KEY]*
* `--partner-api-key STR`: Partner API key, used only by `partner` commands; falls back to --api-key. *[env: BUNNY_PARTNER_API_KEY]*
* `--storage-key STR`: Bunny Storage Zone password. *[env: BUNNY_STORAGE_KEY]*
* `--zone-name STR`: Bunny Storage Zone name. *[env: BUNNY_STORAGE_ZONE]*
* `--region STR`: Storage region: falkenstein, de, ny, la, sg, syd, uk, se, br, jh. *[env: BUNNY_STORAGE_REGION]* *[default: falkenstein]*
* `--output-format CHOICE`: human: tables and text. json: JSON on stdout. jsonl: JSON Lines on stdout, one object per line. json-file: JSON written to --output-file, whose path is printed. With any JSON format, errors are JSON on stderr. *[choices: human, json, jsonl, json-file]* *[env: BUNNY_OUTPUT_FORMAT]* *[default: human]*
* `--output-file STR`: With --output-format json-file: the file to create or overwrite (must end in .json). Empty or TEMPFILE writes a new temp file.
* `--debug`: Log SDK debug output to stderr, including API responses that differ from spec. *[env: BUNNY_DEBUG]*

## bunnycdn storage-zone

Manage Bunny CDN storage zones.

**Global options**:

* `--api-key STR`: Bunny account API key, used by every command except `partner`. *[env: BUNNY_API_KEY]*
* `--partner-api-key STR`: Partner API key, used only by `partner` commands; falls back to --api-key. *[env: BUNNY_PARTNER_API_KEY]*
* `--storage-key STR`: Bunny Storage Zone password. *[env: BUNNY_STORAGE_KEY]*
* `--zone-name STR`: Bunny Storage Zone name. *[env: BUNNY_STORAGE_ZONE]*
* `--region STR`: Storage region: falkenstein, de, ny, la, sg, syd, uk, se, br, jh. *[env: BUNNY_STORAGE_REGION]* *[default: falkenstein]*
* `--output-format CHOICE`: human: tables and text. json: JSON on stdout. jsonl: JSON Lines on stdout, one object per line. json-file: JSON written to --output-file, whose path is printed. With any JSON format, errors are JSON on stderr. *[choices: human, json, jsonl, json-file]* *[env: BUNNY_OUTPUT_FORMAT]* *[default: human]*
* `--output-file STR`: With --output-format json-file: the file to create or overwrite (must end in .json). Empty or TEMPFILE writes a new temp file.
* `--debug`: Log SDK debug output to stderr, including API responses that differ from spec. *[env: BUNNY_DEBUG]*

### bunnycdn storage-zone list

```console
bunnycdn storage-zone list
```

List all storage zones.

### bunnycdn storage-zone get

```console
bunnycdn storage-zone get ID
```

Get a storage zone by ID.

**Arguments**:

* `ID`: Storage zone ID **[required]**

### bunnycdn storage-zone create

```console
bunnycdn storage-zone create --name STR
```

Create a new storage zone.

**Parameters**:

* `--name STR`: Storage zone name: lowercase letters, numbers and hyphens, globally unique **[required]**

### bunnycdn storage-zone delete

```console
bunnycdn storage-zone delete [OPTIONS] ID
```

Delete a storage zone (prompts for confirmation).

**Arguments**:

* `ID`: Storage zone ID **[required]**

**Parameters**:

* `--yes, -y`: Skip confirmation prompt *[default: False]*

### bunnycdn storage-zone update

```console
bunnycdn storage-zone update [OPTIONS] ID
```

Update storage zone fields using --set KEY=VALUE.

Only the fields you pass change; the output lists what differed.

**Arguments**:

* `ID`: Storage zone ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"'

## bunnycdn storage

Manage Bunny CDN storage files.

**Global options**:

* `--api-key STR`: Bunny account API key, used by every command except `partner`. *[env: BUNNY_API_KEY]*
* `--partner-api-key STR`: Partner API key, used only by `partner` commands; falls back to --api-key. *[env: BUNNY_PARTNER_API_KEY]*
* `--storage-key STR`: Bunny Storage Zone password. *[env: BUNNY_STORAGE_KEY]*
* `--zone-name STR`: Bunny Storage Zone name. *[env: BUNNY_STORAGE_ZONE]*
* `--region STR`: Storage region: falkenstein, de, ny, la, sg, syd, uk, se, br, jh. *[env: BUNNY_STORAGE_REGION]* *[default: falkenstein]*
* `--output-format CHOICE`: human: tables and text. json: JSON on stdout. jsonl: JSON Lines on stdout, one object per line. json-file: JSON written to --output-file, whose path is printed. With any JSON format, errors are JSON on stderr. *[choices: human, json, jsonl, json-file]* *[env: BUNNY_OUTPUT_FORMAT]* *[default: human]*
* `--output-file STR`: With --output-format json-file: the file to create or overwrite (must end in .json). Empty or TEMPFILE writes a new temp file.
* `--debug`: Log SDK debug output to stderr, including API responses that differ from spec. *[env: BUNNY_DEBUG]*

### bunnycdn storage list

```console
bunnycdn storage list [ARGS]
```

List files and directories at a storage path.

Paths are relative to the root of the storage zone
(BUNNY_STORAGE_ZONE); directory paths end with /.

**Arguments**:

* `PATH`: Directory to list, relative to the zone root and ending with / (default: root) *[default: /]*

### bunnycdn storage upload

```console
bunnycdn storage upload LOCAL_PATH REMOTE_PATH
```

Upload a local file to storage.

Replaces any existing file at the destination.

**Arguments**:

* `LOCAL_PATH`: Local file to upload, e.g. ./logo.png **[required]**
* `REMOTE_PATH`: Destination file path relative to the zone root, e.g. images/logo.png **[required]**

### bunnycdn storage download

```console
bunnycdn storage download REMOTE_PATH LOCAL_PATH
```

Download a storage file to local filesystem. Overwrites local_path if it exists.

**Arguments**:

* `REMOTE_PATH`: File to download, relative to the zone root, e.g. images/logo.png **[required]**
* `LOCAL_PATH`: Local file to write; overwritten if it exists **[required]**

### bunnycdn storage delete

```console
bunnycdn storage delete [OPTIONS] REMOTE_PATH
```

Delete a file from storage (prompts for confirmation).

**Arguments**:

* `REMOTE_PATH`: File to delete, relative to the zone root **[required]**

**Parameters**:

* `--yes, -y`: Skip confirmation prompt *[default: False]*

## bunnycdn dns-zone

Manage Bunny CDN DNS zones.

**Global options**:

* `--api-key STR`: Bunny account API key, used by every command except `partner`. *[env: BUNNY_API_KEY]*
* `--partner-api-key STR`: Partner API key, used only by `partner` commands; falls back to --api-key. *[env: BUNNY_PARTNER_API_KEY]*
* `--storage-key STR`: Bunny Storage Zone password. *[env: BUNNY_STORAGE_KEY]*
* `--zone-name STR`: Bunny Storage Zone name. *[env: BUNNY_STORAGE_ZONE]*
* `--region STR`: Storage region: falkenstein, de, ny, la, sg, syd, uk, se, br, jh. *[env: BUNNY_STORAGE_REGION]* *[default: falkenstein]*
* `--output-format CHOICE`: human: tables and text. json: JSON on stdout. jsonl: JSON Lines on stdout, one object per line. json-file: JSON written to --output-file, whose path is printed. With any JSON format, errors are JSON on stderr. *[choices: human, json, jsonl, json-file]* *[env: BUNNY_OUTPUT_FORMAT]* *[default: human]*
* `--output-file STR`: With --output-format json-file: the file to create or overwrite (must end in .json). Empty or TEMPFILE writes a new temp file.
* `--debug`: Log SDK debug output to stderr, including API responses that differ from spec. *[env: BUNNY_DEBUG]*

### bunnycdn dns-zone record

Manage DNS records within a zone.

**Commands**:

* [`add`](#bunnycdn-dns-zone-record-add): Add a DNS record to a zone.
* [`delete`](#bunnycdn-dns-zone-record-delete): Delete a DNS record (prompts for confirmation).
* [`list`](#bunnycdn-dns-zone-record-list): List a zone's DNS records, sorted by type then name.
* [`update`](#bunnycdn-dns-zone-record-update): Update a DNS record using --set KEY=VALUE.

#### bunnycdn dns-zone record add

```console
bunnycdn dns-zone record add --type STR --name STR --value STR [OPTIONS] ZONE_ID
```

Add a DNS record to a zone.

A and AAAA values must be valid IPv4 and IPv6 addresses. MX records
need --priority; SRV records need --priority, --weight and --port.

**Arguments**:

* `ZONE_ID`: DNS zone ID **[required]**

**Parameters**:

* `--type STR`: Record type, case-insensitive: A, AAAA, CNAME, TXT, MX, Redirect, Flatten, PullZone, SRV, CAA, PTR, Script, NS, SVCB, HTTPS, TLSA **[required]**
* `--name STR`: Record name relative to the zone: www, mail, or @ for the zone root **[required]**
* `--value STR`: Record value: an IPv4 address for A, IPv6 for AAAA (both checked); a hostname for CNAME/MX; text for TXT **[required]**
* `--ttl INT`: TTL in seconds *[default: 300]*
* `--priority INT`: Priority; required for MX and SRV, rejected otherwise
* `--weight INT`: Weight; required for SRV, rejected otherwise
* `--port INT`: Port; required for SRV, rejected otherwise

#### bunnycdn dns-zone record list

```console
bunnycdn dns-zone record list ZONE_ID
```

List a zone's DNS records, sorted by type then name.

Use the Id column with `record update` and `record delete`. The name
@ is the zone root.

**Arguments**:

* `ZONE_ID`: DNS zone ID **[required]**

#### bunnycdn dns-zone record update

```console
bunnycdn dns-zone record update [OPTIONS] ZONE_ID RECORD_ID
```

Update a DNS record using --set KEY=VALUE.

Type accepts a name (A, MX, ...) or its number. A new Value for an A
or AAAA record is checked to be an IPv4 or IPv6 address.

**Arguments**:

* `ZONE_ID`: DNS zone ID **[required]**
* `RECORD_ID`: DNS record ID (the Id column of `record list`) **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"'

#### bunnycdn dns-zone record delete

```console
bunnycdn dns-zone record delete [OPTIONS] ZONE_ID RECORD_ID
```

Delete a DNS record (prompts for confirmation).

**Arguments**:

* `ZONE_ID`: DNS zone ID **[required]**
* `RECORD_ID`: DNS record ID (the Id column of `record list`) **[required]**

**Parameters**:

* `--yes, -y`: Skip confirmation prompt *[default: False]*

### bunnycdn dns-zone list

```console
bunnycdn dns-zone list
```

List all DNS zones.

### bunnycdn dns-zone get

```console
bunnycdn dns-zone get ID
```

Get a DNS zone by ID.

**Arguments**:

* `ID`: DNS zone ID **[required]**

### bunnycdn dns-zone create

```console
bunnycdn dns-zone create --domain STR
```

Create a new DNS zone.

**Parameters**:

* `--domain STR`: Domain to host, e.g. example.com (a registered domain, no https://) **[required]**

### bunnycdn dns-zone delete

```console
bunnycdn dns-zone delete [OPTIONS] ID
```

Delete a DNS zone (prompts for confirmation).

**Arguments**:

* `ID`: DNS zone ID **[required]**

**Parameters**:

* `--yes, -y`: Skip confirmation prompt *[default: False]*

## bunnycdn load-balancer

Manage Bunny CDN load balancers.

**Global options**:

* `--api-key STR`: Bunny account API key, used by every command except `partner`. *[env: BUNNY_API_KEY]*
* `--partner-api-key STR`: Partner API key, used only by `partner` commands; falls back to --api-key. *[env: BUNNY_PARTNER_API_KEY]*
* `--storage-key STR`: Bunny Storage Zone password. *[env: BUNNY_STORAGE_KEY]*
* `--zone-name STR`: Bunny Storage Zone name. *[env: BUNNY_STORAGE_ZONE]*
* `--region STR`: Storage region: falkenstein, de, ny, la, sg, syd, uk, se, br, jh. *[env: BUNNY_STORAGE_REGION]* *[default: falkenstein]*
* `--output-format CHOICE`: human: tables and text. json: JSON on stdout. jsonl: JSON Lines on stdout, one object per line. json-file: JSON written to --output-file, whose path is printed. With any JSON format, errors are JSON on stderr. *[choices: human, json, jsonl, json-file]* *[env: BUNNY_OUTPUT_FORMAT]* *[default: human]*
* `--output-file STR`: With --output-format json-file: the file to create or overwrite (must end in .json). Empty or TEMPFILE writes a new temp file.
* `--debug`: Log SDK debug output to stderr, including API responses that differ from spec. *[env: BUNNY_DEBUG]*

### bunnycdn load-balancer origin-group

Manage load balancer origin groups.

**Commands**:

* [`add`](#bunnycdn-load-balancer-origin-group-add): Add an origin group.
* [`delete`](#bunnycdn-load-balancer-origin-group-delete): Delete an origin group (prompts for confirmation).
* [`update`](#bunnycdn-load-balancer-origin-group-update): Update an origin group using --set KEY=VALUE.

#### bunnycdn load-balancer origin-group add

```console
bunnycdn load-balancer origin-group add [OPTIONS] LB_ID
```

Add an origin group.

**Arguments**:

* `LB_ID`: Load balancer ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"'

#### bunnycdn load-balancer origin-group update

```console
bunnycdn load-balancer origin-group update [OPTIONS] LB_ID GROUP_ID
```

Update an origin group using --set KEY=VALUE.

**Arguments**:

* `LB_ID`: Load balancer ID **[required]**
* `GROUP_ID`: Origin group ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"'

#### bunnycdn load-balancer origin-group delete

```console
bunnycdn load-balancer origin-group delete [OPTIONS] LB_ID GROUP_ID
```

Delete an origin group (prompts for confirmation).

**Arguments**:

* `LB_ID`: Load balancer ID **[required]**
* `GROUP_ID`: Origin group ID **[required]**

**Parameters**:

* `--yes, -y`: Skip confirmation prompt *[default: False]*

### bunnycdn load-balancer origin

Manage origins within an origin group.

**Commands**:

* [`add`](#bunnycdn-load-balancer-origin-add): Add an origin to a group.
* [`delete`](#bunnycdn-load-balancer-origin-delete): Delete an origin (prompts for confirmation).
* [`update`](#bunnycdn-load-balancer-origin-update): Update an origin using --set KEY=VALUE.

#### bunnycdn load-balancer origin add

```console
bunnycdn load-balancer origin add [OPTIONS] LB_ID GROUP_ID
```

Add an origin to a group.

**Arguments**:

* `LB_ID`: Load balancer ID **[required]**
* `GROUP_ID`: Origin group ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"'

#### bunnycdn load-balancer origin update

```console
bunnycdn load-balancer origin update [OPTIONS] LB_ID GROUP_ID ORIGIN_ID
```

Update an origin using --set KEY=VALUE.

**Arguments**:

* `LB_ID`: Load balancer ID **[required]**
* `GROUP_ID`: Origin group ID **[required]**
* `ORIGIN_ID`: Origin ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"'

#### bunnycdn load-balancer origin delete

```console
bunnycdn load-balancer origin delete [OPTIONS] LB_ID GROUP_ID ORIGIN_ID
```

Delete an origin (prompts for confirmation).

**Arguments**:

* `LB_ID`: Load balancer ID **[required]**
* `GROUP_ID`: Origin group ID **[required]**
* `ORIGIN_ID`: Origin ID **[required]**

**Parameters**:

* `--yes, -y`: Skip confirmation prompt *[default: False]*

### bunnycdn load-balancer list

```console
bunnycdn load-balancer list [OPTIONS]
```

List load balancers.

**Parameters**:

* `--page INT`: Page number *[default: 1]*
* `--count INT`: Items per page *[default: 50]*

### bunnycdn load-balancer get

```console
bunnycdn load-balancer get ID
```

Get a load balancer by ID.

**Arguments**:

* `ID`: Load balancer ID **[required]**

### bunnycdn load-balancer create

```console
bunnycdn load-balancer create --name STR [OPTIONS]
```

Create a load balancer.

**Parameters**:

* `--name STR`: Load balancer name, e.g. my-lb **[required]**
* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"'

### bunnycdn load-balancer update

```console
bunnycdn load-balancer update [OPTIONS] ID
```

Update load balancer fields using --set KEY=VALUE.

Only the fields you pass change.

**Arguments**:

* `ID`: Load balancer ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"'

### bunnycdn load-balancer delete

```console
bunnycdn load-balancer delete [OPTIONS] ID
```

Delete a load balancer (prompts for confirmation).

**Arguments**:

* `ID`: Load balancer ID **[required]**

**Parameters**:

* `--yes, -y`: Skip confirmation prompt *[default: False]*

### bunnycdn load-balancer stats

```console
bunnycdn load-balancer stats [OPTIONS] ID
```

Get load balancer statistics.

**Arguments**:

* `ID`: Load balancer ID **[required]**

**Parameters**:

* `--from STR`: Start: YYYY-MM-DD, an ISO timestamp, or relative: now, today, yesterday, 30m, 24h, 7d, 2w *[default: 7d]*
* `--to STR`: End: YYYY-MM-DD, an ISO timestamp, or relative: now, today, yesterday, 30m, 24h, 7d, 2w *[default: today]*
* `--hourly, --no-hourly`: Hourly instead of daily data points *[default: False]*

### bunnycdn load-balancer pull-zones

```console
bunnycdn load-balancer pull-zones [OPTIONS] ID
```

Get pull zones attached to a load balancer.

**Arguments**:

* `ID`: Load balancer ID **[required]**

**Parameters**:

* `--from STR`: Start: YYYY-MM-DD, an ISO timestamp, or relative: now, today, yesterday, 30m, 24h, 7d, 2w *[default: 7d]*
* `--to STR`: End: YYYY-MM-DD, an ISO timestamp, or relative: now, today, yesterday, 30m, 24h, 7d, 2w *[default: today]*

### bunnycdn load-balancer account-stats

```console
bunnycdn load-balancer account-stats [OPTIONS]
```

Get account-wide load balancer statistics.

**Parameters**:

* `--from STR`: Start: YYYY-MM-DD, an ISO timestamp, or relative: now, today, yesterday, 30m, 24h, 7d, 2w *[default: 7d]*
* `--to STR`: End: YYYY-MM-DD, an ISO timestamp, or relative: now, today, yesterday, 30m, 24h, 7d, 2w *[default: today]*

### bunnycdn load-balancer usage

```console
bunnycdn load-balancer usage [OPTIONS] ID
```

Get load balancer usage.

**Arguments**:

* `ID`: Load balancer ID **[required]**

**Parameters**:

* `--year INT`: Year, e.g. 2026 (default: this year, UTC)
* `--month INT`: Month 1-12 (default: this month, UTC)

## bunnycdn video-library

Manage Bunny CDN video libraries.

**Global options**:

* `--api-key STR`: Bunny account API key, used by every command except `partner`. *[env: BUNNY_API_KEY]*
* `--partner-api-key STR`: Partner API key, used only by `partner` commands; falls back to --api-key. *[env: BUNNY_PARTNER_API_KEY]*
* `--storage-key STR`: Bunny Storage Zone password. *[env: BUNNY_STORAGE_KEY]*
* `--zone-name STR`: Bunny Storage Zone name. *[env: BUNNY_STORAGE_ZONE]*
* `--region STR`: Storage region: falkenstein, de, ny, la, sg, syd, uk, se, br, jh. *[env: BUNNY_STORAGE_REGION]* *[default: falkenstein]*
* `--output-format CHOICE`: human: tables and text. json: JSON on stdout. jsonl: JSON Lines on stdout, one object per line. json-file: JSON written to --output-file, whose path is printed. With any JSON format, errors are JSON on stderr. *[choices: human, json, jsonl, json-file]* *[env: BUNNY_OUTPUT_FORMAT]* *[default: human]*
* `--output-file STR`: With --output-format json-file: the file to create or overwrite (must end in .json). Empty or TEMPFILE writes a new temp file.
* `--debug`: Log SDK debug output to stderr, including API responses that differ from spec. *[env: BUNNY_DEBUG]*

### bunnycdn video-library list

```console
bunnycdn video-library list
```

List all video libraries.

### bunnycdn video-library get

```console
bunnycdn video-library get ID
```

Get a video library by ID.

**Arguments**:

* `ID`: Video library ID **[required]**

### bunnycdn video-library create

```console
bunnycdn video-library create --name STR
```

Create a new video library.

**Parameters**:

* `--name STR`: Name for the new video library (any text, e.g. my-videos) **[required]**

### bunnycdn video-library delete

```console
bunnycdn video-library delete [OPTIONS] ID
```

Delete a video library (prompts for confirmation).

**Arguments**:

* `ID`: Video library ID **[required]**

**Parameters**:

* `--yes, -y`: Skip confirmation prompt *[default: False]*

### bunnycdn video-library update

```console
bunnycdn video-library update [OPTIONS] ID
```

Update video library fields using --set KEY=VALUE.

Only the fields you pass change; the output lists what differed.

**Arguments**:

* `ID`: Video library ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"'

## bunnycdn shield

Manage Bunny Shield (WAF) zones and rules.

**Global options**:

* `--api-key STR`: Bunny account API key, used by every command except `partner`. *[env: BUNNY_API_KEY]*
* `--partner-api-key STR`: Partner API key, used only by `partner` commands; falls back to --api-key. *[env: BUNNY_PARTNER_API_KEY]*
* `--storage-key STR`: Bunny Storage Zone password. *[env: BUNNY_STORAGE_KEY]*
* `--zone-name STR`: Bunny Storage Zone name. *[env: BUNNY_STORAGE_ZONE]*
* `--region STR`: Storage region: falkenstein, de, ny, la, sg, syd, uk, se, br, jh. *[env: BUNNY_STORAGE_REGION]* *[default: falkenstein]*
* `--output-format CHOICE`: human: tables and text. json: JSON on stdout. jsonl: JSON Lines on stdout, one object per line. json-file: JSON written to --output-file, whose path is printed. With any JSON format, errors are JSON on stderr. *[choices: human, json, jsonl, json-file]* *[env: BUNNY_OUTPUT_FORMAT]* *[default: human]*
* `--output-file STR`: With --output-format json-file: the file to create or overwrite (must end in .json). Empty or TEMPFILE writes a new temp file.
* `--debug`: Log SDK debug output to stderr, including API responses that differ from spec. *[env: BUNNY_DEBUG]*

### bunnycdn shield zone

Shield zones.

**Commands**:

* [`create`](#bunnycdn-shield-zone-create): Create a Shield zone for a pull zone.
* [`get`](#bunnycdn-shield-zone-get): Get a Shield zone by ID.
* [`get-by-pull-zone`](#bunnycdn-shield-zone-get-by-pull-zone): Get the Shield zone mapped to a pull zone.
* [`list`](#bunnycdn-shield-zone-list): List all Shield zones.
* [`update`](#bunnycdn-shield-zone-update): Update a Shield zone.

#### bunnycdn shield zone list

```console
bunnycdn shield zone list
```

List all Shield zones.

#### bunnycdn shield zone get

```console
bunnycdn shield zone get ID
```

Get a Shield zone by ID.

**Arguments**:

* `ID`: Shield zone ID **[required]**

#### bunnycdn shield zone get-by-pull-zone

```console
bunnycdn shield zone get-by-pull-zone PULL_ZONE_ID
```

Get the Shield zone mapped to a pull zone.

**Arguments**:

* `PULL_ZONE_ID`: Pull zone ID **[required]**

#### bunnycdn shield zone create

```console
bunnycdn shield zone create [OPTIONS] PULL_ZONE_ID
```

Create a Shield zone for a pull zone.

**Arguments**:

* `PULL_ZONE_ID`: Pull zone ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"'

#### bunnycdn shield zone update

```console
bunnycdn shield zone update --set STR... ID
```

Update a Shield zone.

**Arguments**:

* `ID`: Shield zone ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"' **[required]**

### bunnycdn shield waf

WAF rules, profiles and triggered rules.

**Commands**:

* [`custom-rule`](#bunnycdn-shield-waf-custom-rule): Custom WAF rules.
* [`engine-config`](#bunnycdn-shield-waf-engine-config): Show WAF engine configuration.
* [`enums`](#bunnycdn-shield-waf-enums): Show WAF enum values.
* [`profiles`](#bunnycdn-shield-waf-profiles): List WAF profiles.
* [`review`](#bunnycdn-shield-waf-review): Review a triggered WAF rule.
* [`rules`](#bunnycdn-shield-waf-rules): List WAF rules.
* [`triggered`](#bunnycdn-shield-waf-triggered): List triggered WAF rules.

#### bunnycdn shield waf custom-rule

Custom WAF rules.

##### bunnycdn shield waf custom-rule list

```console
bunnycdn shield waf custom-rule list ZONE_ID
```

List custom WAF rules.

**Arguments**:

* `ZONE_ID`: Shield zone ID **[required]**

##### bunnycdn shield waf custom-rule get

```console
bunnycdn shield waf custom-rule get ID
```

Get a custom WAF rule.

**Arguments**:

* `ID`: Rule ID **[required]**

##### bunnycdn shield waf custom-rule create

```console
bunnycdn shield waf custom-rule create --set STR... ZONE_ID
```

Create a custom WAF rule (e.g. --set ruleName=x --set ruleConfiguration='{...}').

**Arguments**:

* `ZONE_ID`: Shield zone ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"' **[required]**

##### bunnycdn shield waf custom-rule update

```console
bunnycdn shield waf custom-rule update --set STR... ID
```

Update a custom WAF rule.

**Arguments**:

* `ID`: Rule ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"' **[required]**

##### bunnycdn shield waf custom-rule delete

```console
bunnycdn shield waf custom-rule delete [OPTIONS] ID
```

Delete a custom WAF rule (prompts for confirmation).

**Arguments**:

* `ID`: Rule ID **[required]**

**Parameters**:

* `--yes, -y`: Skip confirmation prompt *[default: False]*

#### bunnycdn shield waf rules

```console
bunnycdn shield waf rules ZONE_ID
```

List WAF rules.

**Arguments**:

* `ZONE_ID`: Shield zone ID **[required]**

#### bunnycdn shield waf profiles

```console
bunnycdn shield waf profiles
```

List WAF profiles.

#### bunnycdn shield waf enums

```console
bunnycdn shield waf enums
```

Show WAF enum values.

#### bunnycdn shield waf engine-config

```console
bunnycdn shield waf engine-config
```

Show WAF engine configuration.

#### bunnycdn shield waf triggered

```console
bunnycdn shield waf triggered ZONE_ID
```

List triggered WAF rules.

**Arguments**:

* `ZONE_ID`: Shield zone ID **[required]**

#### bunnycdn shield waf review

```console
bunnycdn shield waf review --action STR ZONE_ID RULE_ID
```

Review a triggered WAF rule.

Choose a decision for a rule listed by `shield waf triggered`: ignore
the trigger, keep the rule but only log matches, or disable the rule.

**Arguments**:

* `ZONE_ID`: Shield zone ID **[required]**
* `RULE_ID`: Triggered rule ID, as listed by `shield waf triggered` **[required]**

**Parameters**:

* `--action STR`: What to do with the rule: ignore (0), log-only (1) or disable-rule (2) **[required]**

### bunnycdn shield rate-limit

Rate limit rules.

**Commands**:

* [`create`](#bunnycdn-shield-rate-limit-create): Create a rate limit.
* [`delete`](#bunnycdn-shield-rate-limit-delete): Delete a rate limit (prompts for confirmation).
* [`get`](#bunnycdn-shield-rate-limit-get): Get a rate limit.
* [`list`](#bunnycdn-shield-rate-limit-list): List rate limits.
* [`update`](#bunnycdn-shield-rate-limit-update): Update a rate limit.

#### bunnycdn shield rate-limit list

```console
bunnycdn shield rate-limit list ZONE_ID
```

List rate limits.

**Arguments**:

* `ZONE_ID`: Shield zone ID **[required]**

#### bunnycdn shield rate-limit get

```console
bunnycdn shield rate-limit get ID
```

Get a rate limit.

**Arguments**:

* `ID`: Rate limit ID **[required]**

#### bunnycdn shield rate-limit create

```console
bunnycdn shield rate-limit create --set STR... ZONE_ID
```

Create a rate limit.

**Arguments**:

* `ZONE_ID`: Shield zone ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"' **[required]**

#### bunnycdn shield rate-limit update

```console
bunnycdn shield rate-limit update --set STR... ID
```

Update a rate limit.

**Arguments**:

* `ID`: Rate limit ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"' **[required]**

#### bunnycdn shield rate-limit delete

```console
bunnycdn shield rate-limit delete [OPTIONS] ID
```

Delete a rate limit (prompts for confirmation).

**Arguments**:

* `ID`: Rate limit ID **[required]**

**Parameters**:

* `--yes, -y`: Skip confirmation prompt *[default: False]*

### bunnycdn shield access-list

Access lists.

**Commands**:

* [`configure`](#bunnycdn-shield-access-list-configure): Update an access list's configuration (isEnabled, action).
* [`create`](#bunnycdn-shield-access-list-create): Create a custom access list.
* [`delete`](#bunnycdn-shield-access-list-delete): Delete a custom access list (prompts for confirmation).
* [`get`](#bunnycdn-shield-access-list-get): Get an access list.
* [`list`](#bunnycdn-shield-access-list-list): List access lists (managed and custom).
* [`update`](#bunnycdn-shield-access-list-update): Update a custom access list.

#### bunnycdn shield access-list list

```console
bunnycdn shield access-list list ZONE_ID
```

List access lists (managed and custom).

**Arguments**:

* `ZONE_ID`: Shield zone ID **[required]**

#### bunnycdn shield access-list get

```console
bunnycdn shield access-list get ZONE_ID ID
```

Get an access list.

**Arguments**:

* `ZONE_ID`: Shield zone ID **[required]**
* `ID`: Access list ID **[required]**

#### bunnycdn shield access-list create

```console
bunnycdn shield access-list create --set STR... ZONE_ID
```

Create a custom access list.

**Arguments**:

* `ZONE_ID`: Shield zone ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"' **[required]**

#### bunnycdn shield access-list update

```console
bunnycdn shield access-list update --set STR... ZONE_ID ID
```

Update a custom access list.

**Arguments**:

* `ZONE_ID`: Shield zone ID **[required]**
* `ID`: Access list ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"' **[required]**

#### bunnycdn shield access-list configure

```console
bunnycdn shield access-list configure --set STR... ZONE_ID ID
```

Update an access list's configuration (isEnabled, action).

**Arguments**:

* `ZONE_ID`: Shield zone ID **[required]**
* `ID`: Access list configuration ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"' **[required]**

#### bunnycdn shield access-list delete

```console
bunnycdn shield access-list delete [OPTIONS] ZONE_ID ID
```

Delete a custom access list (prompts for confirmation).

**Arguments**:

* `ZONE_ID`: Shield zone ID **[required]**
* `ID`: Access list ID **[required]**

**Parameters**:

* `--yes, -y`: Skip confirmation prompt *[default: False]*

### bunnycdn shield bot-detection

Bot detection settings.

**Commands**:

* [`get`](#bunnycdn-shield-bot-detection-get): Get bot detection configuration.
* [`update`](#bunnycdn-shield-bot-detection-update): Update bot detection configuration.

#### bunnycdn shield bot-detection get

```console
bunnycdn shield bot-detection get ZONE_ID
```

Get bot detection configuration.

**Arguments**:

* `ZONE_ID`: Shield zone ID **[required]**

#### bunnycdn shield bot-detection update

```console
bunnycdn shield bot-detection update --set STR... ZONE_ID
```

Update bot detection configuration.

**Arguments**:

* `ZONE_ID`: Shield zone ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"' **[required]**

### bunnycdn shield event-log

Shield event logs.

**Commands**:

* [`get`](#bunnycdn-shield-event-log-get): Get event logs for a date.
* [`search`](#bunnycdn-shield-event-log-search): Search event logs.

#### bunnycdn shield event-log get

```console
bunnycdn shield event-log get ZONE_ID DATE CONTINUATION_TOKEN
```

Get event logs for a date.

DATE may also be the API's own MM-dd-yyyy. Pass the continuation token
from the previous response to page on.

**Arguments**:

* `ZONE_ID`: Shield zone ID **[required]**
* `DATE`: Day: YYYY-MM-DD, an ISO timestamp, or relative: now, today, yesterday, 30m, 24h, 7d, 2w, or MM-dd-yyyy **[required]**
* `CONTINUATION_TOKEN`: Continuation token from the previous response (first page: try _) **[required]**

#### bunnycdn shield event-log search

```console
bunnycdn shield event-log search --set STR... ZONE_ID
```

Search event logs.

Body fields include query, page, pageSize, groupBy and buckets. `from`
and `to` are passed through unchanged; the API does not document their
units.

**Arguments**:

* `ZONE_ID`: Shield zone ID **[required]**

**Parameters**:

* `--set STR..., --empty-set`: API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and '["US"]' keep their types; quote to force a string: Name='"123"' **[required]**

### bunnycdn shield metrics

```console
bunnycdn shield metrics ZONE_ID
```

Show the metrics overview for a Shield zone.

**Arguments**:

* `ZONE_ID`: Shield zone ID **[required]**

## bunnycdn api-key

Manage scoped API keys (keys limited to permissions, resources, IPs and an expiry).

**Global options**:

* `--api-key STR`: Bunny account API key, used by every command except `partner`. *[env: BUNNY_API_KEY]*
* `--partner-api-key STR`: Partner API key, used only by `partner` commands; falls back to --api-key. *[env: BUNNY_PARTNER_API_KEY]*
* `--storage-key STR`: Bunny Storage Zone password. *[env: BUNNY_STORAGE_KEY]*
* `--zone-name STR`: Bunny Storage Zone name. *[env: BUNNY_STORAGE_ZONE]*
* `--region STR`: Storage region: falkenstein, de, ny, la, sg, syd, uk, se, br, jh. *[env: BUNNY_STORAGE_REGION]* *[default: falkenstein]*
* `--output-format CHOICE`: human: tables and text. json: JSON on stdout. jsonl: JSON Lines on stdout, one object per line. json-file: JSON written to --output-file, whose path is printed. With any JSON format, errors are JSON on stderr. *[choices: human, json, jsonl, json-file]* *[env: BUNNY_OUTPUT_FORMAT]* *[default: human]*
* `--output-file STR`: With --output-format json-file: the file to create or overwrite (must end in .json). Empty or TEMPFILE writes a new temp file.
* `--debug`: Log SDK debug output to stderr, including API responses that differ from spec. *[env: BUNNY_DEBUG]*

### bunnycdn api-key list

```console
bunnycdn api-key list
```

List all scoped API keys (never the secrets).

### bunnycdn api-key get

```console
bunnycdn api-key get ID
```

Get a scoped API key's settings (never the secret).

**Arguments**:

* `ID`: Scoped API key ID **[required]**

### bunnycdn api-key permissions

```console
bunnycdn api-key permissions
```

List the resource types and permissions you can grant.

Use the resource types with --resource and the permissions with --permission.
WildcardOnly permissions work only with TYPE=* (specific IDs don't grant them).

### bunnycdn api-key create

```console
bunnycdn api-key create --name STR [OPTIONS]
```

Create a scoped API key and print its secret (shown only once).

Keys can't be edited later: use `copy` to make a changed key, then `delete` the old one.

**Parameters**:

* `--name STR`: Key name, unique on the account: a-z, 0-9 and -, starting with a letter or digit **[required]**
* `--append-name-hash, --no-append-name-hash`: Append - and 8 random a-z0-9 characters to --name, so it's unique (ci becomes e.g. ci-k35nw2za) *[default: True]*
* `--permission, -p STR..., --empty-permission`: Permission to grant, e.g. PullZone.Read (repeatable); see `bunnycdn api-key permissions`
* `--resource STR..., --empty-resource`: TYPE=ID[,ID...] or TYPE=* for all of that type (repeatable). TYPE is the permission's prefix (PullZone for PullZone.Read); each permission needs its type listed here. TYPE= (empty) denies the type
* `--ip STR..., --empty-ip`: IP address or CIDR range allowed to use the key (repeatable); default any IP
* `--expires STR`: When the key stops working: YYYY-MM-DD, an ISO timestamp (UTC), or from now: 24h, 90d, 2w; default never
* `--description STR`: Description
* `--global-allow, --no-global-allow`: Full admin on every resource, like the account key; no -p/--resource *[default: False]*

### bunnycdn api-key copy

```console
bunnycdn api-key copy --name STR [OPTIONS] ID
```

Make a new key from an existing one and print its secret (shown only once).

Options you leave out are taken from the source key. --permission and --ip replace the
source's lists; --resource replaces only the resource types you name. The source key
keeps working until you delete it.

**Arguments**:

* `ID`: ID of the key to copy **[required]**

**Parameters**:

* `--name STR`: Name for the new key, unique on the account: a-z, 0-9 and -, starting with a letter or digit **[required]**
* `--append-name-hash, --no-append-name-hash`: Append - and 8 random a-z0-9 characters to --name, so it's unique (ci becomes e.g. ci-k35nw2za) *[default: True]*
* `--permission, -p STR..., --empty-permission`: Permission to grant, e.g. PullZone.Read (repeatable); see `bunnycdn api-key permissions`
* `--resource STR..., --empty-resource`: TYPE=ID[,ID...] or TYPE=* for all of that type (repeatable). TYPE is the permission's prefix (PullZone for PullZone.Read); each permission needs its type listed here. TYPE= (empty) denies the type
* `--ip STR..., --empty-ip`: IP address or CIDR range allowed to use the key (repeatable); default any IP
* `--expires STR`: When the key stops working: YYYY-MM-DD, an ISO timestamp (UTC), or from now: 24h, 90d, 2w; default never
* `--description STR`: Description
* `--any-ip, --no-any-ip`: Drop the source key's IP restrictions (allow any IP) *[default: False]*

### bunnycdn api-key delete

```console
bunnycdn api-key delete [OPTIONS] ID
```

Delete a scoped API key (prompts for confirmation).

**Arguments**:

* `ID`: Scoped API key ID **[required]**

**Parameters**:

* `--yes, -y`: Skip confirmation prompt *[default: False]*

## bunnycdn partner

Partner Portal: customers, billing, pricing. Uses --partner-api-key.

**Global options**:

* `--api-key STR`: Bunny account API key, used by every command except `partner`. *[env: BUNNY_API_KEY]*
* `--partner-api-key STR`: Partner API key, used only by `partner` commands; falls back to --api-key. *[env: BUNNY_PARTNER_API_KEY]*
* `--storage-key STR`: Bunny Storage Zone password. *[env: BUNNY_STORAGE_KEY]*
* `--zone-name STR`: Bunny Storage Zone name. *[env: BUNNY_STORAGE_ZONE]*
* `--region STR`: Storage region: falkenstein, de, ny, la, sg, syd, uk, se, br, jh. *[env: BUNNY_STORAGE_REGION]* *[default: falkenstein]*
* `--output-format CHOICE`: human: tables and text. json: JSON on stdout. jsonl: JSON Lines on stdout, one object per line. json-file: JSON written to --output-file, whose path is printed. With any JSON format, errors are JSON on stderr. *[choices: human, json, jsonl, json-file]* *[env: BUNNY_OUTPUT_FORMAT]* *[default: human]*
* `--output-file STR`: With --output-format json-file: the file to create or overwrite (must end in .json). Empty or TEMPFILE writes a new temp file.
* `--debug`: Log SDK debug output to stderr, including API responses that differ from spec. *[env: BUNNY_DEBUG]*

### bunnycdn partner customer

Partner customers.

**Commands**:

* [`audit`](#bunnycdn-partner-customer-audit): Show a customer's audit log (one page, or every page with --all).
* [`billing`](#bunnycdn-partner-customer-billing): List a customer's billing records.
* [`create`](#bunnycdn-partner-customer-create): Create a customer account.
* [`get`](#bunnycdn-partner-customer-get): Show a customer overview.
* [`invite`](#bunnycdn-partner-customer-invite): Invite a user to become a customer.
* [`invoice`](#bunnycdn-partner-customer-invoice): Download an invoice PDF.
* [`list`](#bunnycdn-partner-customer-list): List customers.
* [`pricing`](#bunnycdn-partner-customer-pricing): Show a customer's pricing.
* [`product`](#bunnycdn-partner-customer-product): Per-customer product access.

#### bunnycdn partner customer product

Per-customer product access.

##### bunnycdn partner customer product list

```console
bunnycdn partner customer product list ID
```

List a customer's products and whether each is enabled.

**Arguments**:

* `ID`: Customer user ID **[required]**

##### bunnycdn partner customer product enable

```console
bunnycdn partner customer product enable ID PRODUCT
```

Enable a product for a customer.

**Arguments**:

* `ID`: Customer user ID **[required]**
* `PRODUCT`: Product name (cdn, database, dns, magic-containers, optimizer, scripting, shield, storage, stream; case and -/_ ignored) or number 1-9 **[required]**

##### bunnycdn partner customer product disable

```console
bunnycdn partner customer product disable ID PRODUCT
```

Disable a product for a customer.

**Arguments**:

* `ID`: Customer user ID **[required]**
* `PRODUCT`: Product name (cdn, database, dns, magic-containers, optimizer, scripting, shield, storage, stream; case and -/_ ignored) or number 1-9 **[required]**

#### bunnycdn partner customer list

```console
bunnycdn partner customer list
```

List customers.

#### bunnycdn partner customer get

```console
bunnycdn partner customer get ID
```

Show a customer overview.

**Arguments**:

* `ID`: Customer user ID **[required]**

#### bunnycdn partner customer create

```console
bunnycdn partner customer create [OPTIONS] EMAIL
```

Create a customer account.

**Arguments**:

* `EMAIL`: Email address of the new customer account **[required]**

**Parameters**:

* `--first-name STR`: Customer's first name
* `--last-name STR`: Customer's last name
* `--country STR`: Two-letter ISO country code, e.g. US, DE
* `--billing-email STR`: Email for invoices, if different from the account email
* `--company-name STR`: Company name, e.g. 'Example Inc'
* `--company-vat-number STR`: Company VAT number, e.g. DE123456789
* `--internal-notes STR`: Free-text note, visible to partners only

#### bunnycdn partner customer invite

```console
bunnycdn partner customer invite EMAIL
```

Invite a user to become a customer.

**Arguments**:

* `EMAIL`: Email address to invite **[required]**

#### bunnycdn partner customer billing

```console
bunnycdn partner customer billing ID
```

List a customer's billing records.

**Arguments**:

* `ID`: Customer user ID **[required]**

#### bunnycdn partner customer invoice

```console
bunnycdn partner customer invoice [OPTIONS] ID BILLING_RECORD_ID
```

Download an invoice PDF.

**Arguments**:

* `ID`: Customer user ID **[required]**
* `BILLING_RECORD_ID`: Billing record ID (the Id column of `customer billing`) **[required]**

**Parameters**:

* `--output, -o STR`: File to write (default: invoice-<ID>.pdf); '-' writes the PDF to stdout

#### bunnycdn partner customer pricing

```console
bunnycdn partner customer pricing ID
```

Show a customer's pricing.

**Arguments**:

* `ID`: Customer user ID **[required]**

#### bunnycdn partner customer audit

```console
bunnycdn partner customer audit [OPTIONS] ID [ARGS]
```

Show a customer's audit log (one page, or every page with --all).

Shows one day. Repeat a filter to match any of several values;
different filters combine.

**Arguments**:

* `ID`: Customer user ID **[required]**
* `DATE`: Day to show: YYYY-MM-DD, an ISO timestamp, or relative: now, today, yesterday, 30m, 24h, 7d, 2w *[default: today]*

**Parameters**:

* `--product STR..., --empty-product`: Only this product, as shown in the Product column (repeatable)
* `--resource-type STR..., --empty-resource-type`: Only this resource type, as shown in the ResourceType column (repeatable)
* `--resource-id STR..., --empty-resource-id`: Only this resource ID, e.g. a pull zone ID (repeatable)
* `--actor-id STR..., --empty-actor-id`: Only actions by this user ID (repeatable)
* `--order CHOICE`: Sort by time; the API default applies if omitted *[choices: ascending, descending]*
* `--limit INT`: Maximum entries per page (default: the API's page size)
* `--all, --no-all`: Follow continuation tokens through all pages *[default: False]*

### bunnycdn partner overview

```console
bunnycdn partner overview
```

Show the partner overview.

### bunnycdn partner contract

```console
bunnycdn partner contract
```

Show the partner contract.

### bunnycdn partner pricing

```console
bunnycdn partner pricing
```

Show the partner pricing.

## bunnycdn purge

```console
bunnycdn purge URL
```

Purge a URL from the CDN cache.

Bunny rate-limits purges per account: about 300/minute for exact URLs and 30/minute
for wildcard purges and whole pull-zone purges.

**Arguments**:

* `URL`: Full URL to purge; a trailing * (quote it) purges everything under the path **[required]**

**Global options**:

* `--api-key STR`: Bunny account API key, used by every command except `partner`. *[env: BUNNY_API_KEY]*
* `--partner-api-key STR`: Partner API key, used only by `partner` commands; falls back to --api-key. *[env: BUNNY_PARTNER_API_KEY]*
* `--storage-key STR`: Bunny Storage Zone password. *[env: BUNNY_STORAGE_KEY]*
* `--zone-name STR`: Bunny Storage Zone name. *[env: BUNNY_STORAGE_ZONE]*
* `--region STR`: Storage region: falkenstein, de, ny, la, sg, syd, uk, se, br, jh. *[env: BUNNY_STORAGE_REGION]* *[default: falkenstein]*
* `--output-format CHOICE`: human: tables and text. json: JSON on stdout. jsonl: JSON Lines on stdout, one object per line. json-file: JSON written to --output-file, whose path is printed. With any JSON format, errors are JSON on stderr. *[choices: human, json, jsonl, json-file]* *[env: BUNNY_OUTPUT_FORMAT]* *[default: human]*
* `--output-file STR`: With --output-format json-file: the file to create or overwrite (must end in .json). Empty or TEMPFILE writes a new temp file.
* `--debug`: Log SDK debug output to stderr, including API responses that differ from spec. *[env: BUNNY_DEBUG]*

## bunnycdn stats

```console
bunnycdn stats [OPTIONS]
```

Display CDN statistics per pull zone.

Bunny reports statistics per whole UTC day, so the range covers every full day from
--from's day through --to's day (--from 12h means today, or yesterday and today
before noon UTC).

**Parameters**:

* `--pull-zone-id INT`: Narrow report to a single pull zone ID
* `--from STR`: Start: YYYY-MM-DD, an ISO timestamp, or relative: now, today, yesterday, 30m, 24h, 7d, 2w *[default: 7d]*
* `--to STR`: End: YYYY-MM-DD, an ISO timestamp, or relative: now, today, yesterday, 30m, 24h, 7d, 2w *[default: today]*
* `--sort-by CHOICE`: Column to sort by (Name sorts A→Z; others sort highest first) *[choices: name, requests-served, bandwidth-used, bandwidth-cached, cache-hit-rate, error]* *[default: name]*

**Global options**:

* `--api-key STR`: Bunny account API key, used by every command except `partner`. *[env: BUNNY_API_KEY]*
* `--partner-api-key STR`: Partner API key, used only by `partner` commands; falls back to --api-key. *[env: BUNNY_PARTNER_API_KEY]*
* `--storage-key STR`: Bunny Storage Zone password. *[env: BUNNY_STORAGE_KEY]*
* `--zone-name STR`: Bunny Storage Zone name. *[env: BUNNY_STORAGE_ZONE]*
* `--region STR`: Storage region: falkenstein, de, ny, la, sg, syd, uk, se, br, jh. *[env: BUNNY_STORAGE_REGION]* *[default: falkenstein]*
* `--output-format CHOICE`: human: tables and text. json: JSON on stdout. jsonl: JSON Lines on stdout, one object per line. json-file: JSON written to --output-file, whose path is printed. With any JSON format, errors are JSON on stderr. *[choices: human, json, jsonl, json-file]* *[env: BUNNY_OUTPUT_FORMAT]* *[default: human]*
* `--output-file STR`: With --output-format json-file: the file to create or overwrite (must end in .json). Empty or TEMPFILE writes a new temp file.
* `--debug`: Log SDK debug output to stderr, including API responses that differ from spec. *[env: BUNNY_DEBUG]*

## bunnycdn billing

```console
bunnycdn billing
```

Display account billing summary.

**Global options**:

* `--api-key STR`: Bunny account API key, used by every command except `partner`. *[env: BUNNY_API_KEY]*
* `--partner-api-key STR`: Partner API key, used only by `partner` commands; falls back to --api-key. *[env: BUNNY_PARTNER_API_KEY]*
* `--storage-key STR`: Bunny Storage Zone password. *[env: BUNNY_STORAGE_KEY]*
* `--zone-name STR`: Bunny Storage Zone name. *[env: BUNNY_STORAGE_ZONE]*
* `--region STR`: Storage region: falkenstein, de, ny, la, sg, syd, uk, se, br, jh. *[env: BUNNY_STORAGE_REGION]* *[default: falkenstein]*
* `--output-format CHOICE`: human: tables and text. json: JSON on stdout. jsonl: JSON Lines on stdout, one object per line. json-file: JSON written to --output-file, whose path is printed. With any JSON format, errors are JSON on stderr. *[choices: human, json, jsonl, json-file]* *[env: BUNNY_OUTPUT_FORMAT]* *[default: human]*
* `--output-file STR`: With --output-format json-file: the file to create or overwrite (must end in .json). Empty or TEMPFILE writes a new temp file.
* `--debug`: Log SDK debug output to stderr, including API responses that differ from spec. *[env: BUNNY_DEBUG]*

## bunnycdn schema

```console
bunnycdn schema
```

Print every command, argument, option and env var as JSON (for scripts and AI agents).

**Global options**:

* `--api-key STR`: Bunny account API key, used by every command except `partner`. *[env: BUNNY_API_KEY]*
* `--partner-api-key STR`: Partner API key, used only by `partner` commands; falls back to --api-key. *[env: BUNNY_PARTNER_API_KEY]*
* `--storage-key STR`: Bunny Storage Zone password. *[env: BUNNY_STORAGE_KEY]*
* `--zone-name STR`: Bunny Storage Zone name. *[env: BUNNY_STORAGE_ZONE]*
* `--region STR`: Storage region: falkenstein, de, ny, la, sg, syd, uk, se, br, jh. *[env: BUNNY_STORAGE_REGION]* *[default: falkenstein]*
* `--output-format CHOICE`: human: tables and text. json: JSON on stdout. jsonl: JSON Lines on stdout, one object per line. json-file: JSON written to --output-file, whose path is printed. With any JSON format, errors are JSON on stderr. *[choices: human, json, jsonl, json-file]* *[env: BUNNY_OUTPUT_FORMAT]* *[default: human]*
* `--output-file STR`: With --output-format json-file: the file to create or overwrite (must end in .json). Empty or TEMPFILE writes a new temp file.
* `--debug`: Log SDK debug output to stderr, including API responses that differ from spec. *[env: BUNNY_DEBUG]*

## bunnycdn docs

```console
bunnycdn docs
```

Print the full command reference as Markdown (also saved as docs/CLI.md).

**Global options**:

* `--api-key STR`: Bunny account API key, used by every command except `partner`. *[env: BUNNY_API_KEY]*
* `--partner-api-key STR`: Partner API key, used only by `partner` commands; falls back to --api-key. *[env: BUNNY_PARTNER_API_KEY]*
* `--storage-key STR`: Bunny Storage Zone password. *[env: BUNNY_STORAGE_KEY]*
* `--zone-name STR`: Bunny Storage Zone name. *[env: BUNNY_STORAGE_ZONE]*
* `--region STR`: Storage region: falkenstein, de, ny, la, sg, syd, uk, se, br, jh. *[env: BUNNY_STORAGE_REGION]* *[default: falkenstein]*
* `--output-format CHOICE`: human: tables and text. json: JSON on stdout. jsonl: JSON Lines on stdout, one object per line. json-file: JSON written to --output-file, whose path is printed. With any JSON format, errors are JSON on stderr. *[choices: human, json, jsonl, json-file]* *[env: BUNNY_OUTPUT_FORMAT]* *[default: human]*
* `--output-file STR`: With --output-format json-file: the file to create or overwrite (must end in .json). Empty or TEMPFILE writes a new temp file.
* `--debug`: Log SDK debug output to stderr, including API responses that differ from spec. *[env: BUNNY_DEBUG]*
