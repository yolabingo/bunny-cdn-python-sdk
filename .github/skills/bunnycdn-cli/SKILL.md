---
name: bunnycdn-cli
description: Manage Bunny CDN (bunny.net) from the shell with the `bunnycdn` CLI from the bunny-cdn-sdk Python package. Use when asked to list, inspect, create, update, purge or delete Bunny pull zones, storage zones and files, DNS zones and records, load balancers, video libraries, Shield/WAF settings, scoped API keys, CDN request logs, statistics, billing, or Partner Portal customers, and no Bunny MCP server is available. Covers discovering commands, JSON output and errors, credentials, and running destructive commands safely.
compatibility: Needs a shell with uv (for uvx) or the bunnycdn command installed, network access to api.bunny.net, and jq for the examples.
license: MIT
---

# bunnycdn CLI for agents

Use `bunnycdn` like an MCP server called through the shell: discover once, call with JSON
output, read JSON errors. Everything about individual commands and options is in
`bunnycdn schema` and `--help`; this skill covers only how to work with them.

## Workflow

1. Run it: `bunnycdn ...` if installed, otherwise `uvx --from 'bunny-cdn-sdk[cli]' bunnycdn ...`.
2. Discover: `bunnycdn schema` once per session (every command, param, type, default, env var,
   as JSON), then `bunnycdn <command> --help` for a command's examples. Don't walk `--help`
   page by page.
3. Call with JSON: pass `--output-format json` before the command
   (`bunnycdn --output-format json pull-zone list`), or set `BUNNY_OUTPUT_FORMAT=json` once.
   The default, `human`, prints tables meant for people. Use `--output-format json-file` for
   large results; it writes the JSON to a temp file and prints only its path. Add
   `--output-file out.json` to write (or overwrite) that file instead. `--output-format jsonl`
   prints one compact JSON object per line, for line-by-line tools.
4. Check the result: exit 0 is success. Otherwise stderr has one JSON line,
   `{"error": {"code", "message", "status", "retryable"}}`; exit 2 means bad usage (fix the
   call), exit 1 an API or runtime error. Retry only when `retryable` is true, with a delay.

## Rules

- **Credentials** come from the env vars shown in `--help` (`BUNNY_API_KEY` and others). Never
  print them, pass them as visible arguments, or search the filesystem for keys. On
  `missing_api_key` or `missing_storage_auth`, ask the user to set the variable.
- **Destructive commands** (`delete`, `purge`, ...) prompt and abort without a terminal. Before
  adding `--yes`, `get` the target, show the user its name, and get their confirmation for that
  exact action.
- **Secrets in output:** `api-key create` and `copy` return the new key's `Key` once. Hand it
  to the user or a secret store; never write it to logs or files the user didn't ask for.
- **Least privilege:** when a script or another agent needs access, suggest a scoped key
  (`bunnycdn api-key permissions`, then `api-key create`) over sharing the account key.
- **Debugging:** add `--debug` for SDK request logs on stderr (secrets redacted).
