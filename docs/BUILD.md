# Build & Development Guide

This project uses **layered tooling** with clear responsibilities:

- **`uv`** — Package manager and virtual environments
- **`poe`** (poethepoet) — Python task orchestration
- **`prek`** — Pre-commit hooks (file validation, formatting, security, workflow lint)
- **`mise`** — Pins the tools that are not Python packages: `jactionlint` (and `uv`) in `.mise.toml`
- **GitHub Actions** — Thin CI/CD layer that calls `poe`

## Quick Start

```bash
mise install              # jactionlint (prek hook) and uv, at the .mise.toml pins
uv run poe install-deps   # Install all dev dependencies and optional extras (incl. CLI)
uv run poe test-all       # Run all checks: lint (auto-fix) + type + models + pytest
```

## Architecture

```
ci.yml  autofix job (same-repo PRs)   →  lint-fix, commit the changes to the PR branch (CI then runs on that commit)
ci.yml  lint job (Python 3.12)        →  test-lint-check (ruff check, ruff format --diff, prek)
                                      →  test-type       (ty)
                                      →  api-types-check (generated models are current)
ci.yml  test job (Python 3.12–3.15)   →  test-pytest     (pytest, 80% coverage gate)
```

`uv run poe test-ci` runs the same four tasks in one go locally.

## Available poe Tasks

Run `uv run poe` to list them all.

### Setup
```bash
uv run poe install-deps   # uv sync --all-groups --all-extras
```

### Dependency updates
```bash
uv run poe deps-bump      # Bump uv.lock, prek hook revs, Action SHA pins and mise tools to the newest allowed versions
```

A second run makes no changes. The task obeys the 3-day cooldown (`exclude-newer`, `--cooldown-days`, `--min-age`), but mise tools have no cooldown. The task keeps uv on its current minor version, because a new uv minor version can break the build. To move to a new uv minor version, change the `uv_build` bound in `pyproject.toml` at the same time. The `dependency-updates` skill (`.claude/skills/dependency-updates/`) gives the full procedure, which includes the Bunny API spec updates.

### Checks
```bash
uv run poe lint-fix       # ruff check --fix + ruff format on src/ tests/ (the CI autofix job runs this)
uv run poe test-lint      # lint-fix, cli-docs, then prek on all files
uv run poe test-lint-check  # check-only: ruff check + ruff format --diff + cli-docs-check, then prek; fails instead of fixing
uv run poe test-type      # ty check src/
uv run poe test-audit     # uv audit: known vulnerabilities in uv.lock (also a prek hook; CI skips the hook and runs this as a non-blocking step)
uv run poe test-pytest    # pytest in parallel, fails under 80% coverage
uv run poe test-cov       # pytest + HTML coverage report in htmlcov/
uv run poe test-all       # test-lint → test-type → api-types-check → test-pytest (run before finishing a change)
uv run poe test-ci        # test-lint-check → test-type → api-types-check → test-pytest (what CI runs)
```

### Live smoke tests

`tests/smoke/` calls the real Bunny API. These tests are marked `smoke`, left out of every other pytest run (including `test-all` and CI). `test-smoke` (`tools/run_smoke.py`) reads the account API key from `BUNNYCDN_API_PYTEST`, or from stdin with `--stdin`, and stops with an error if neither gives one. Other arguments go to pytest. Use a test account: a run creates a pull zone named `pytest-smoke-<epoch>-<hex>`, changes its settings, edge rules and hostnames, purges its cache, reads its stats and logs, and deletes it. Leftover `pytest-smoke-*` zones more than an hour old are deleted when the next run starts.

```bash
BUNNYCDN_API_PYTEST=... uv run poe test-smoke   # or: ksm exec / op run -- uv run poe test-smoke
uv run poe test-smoke --stdin                  # hidden prompt on a terminal; or pipe it: op read ... | uv run poe test-smoke --stdin
```

The custom hostname test adds `<zone name>.smoke.test` to the zone and removes it again, without changing DNS. `.test` is a reserved top-level domain that no other account can own (Bunny refuses hostnames under domains owned by other accounts). To use a domain on your own account instead, set `BUNNYCDN_PYTEST_DOMAIN`.

Timeouts: 30 s per HTTP request (with 2 retries on 429 and 5xx responses and on network errors) and 120 s per test (SIGALRM, Unix only).

### Build
```bash
uv run poe build          # Clean build/, dist/ and build wheel + sdist into dist/
```

### CLI docs
```bash
uv run poe cli-docs        # Regenerate docs/CLI.md from `bunnycdn docs` (test-lint runs this, so test-all keeps it current)
uv run poe cli-docs-check  # Exit 1 if docs/CLI.md is out of date (test-lint-check runs this, so CI fails on drift)
```

`docs/CLI.md` is generated: don't edit it by hand. Change command docstrings and `help=` text instead.

### Version
```bash
uv run poe version        # Show current version
uv run poe version-patch  # X.Y.Z → X.Y.Z+1, then changelog
uv run poe version-minor  # X.Y.Z → X.Y+1.0, then changelog
uv run poe version-major  # X.Y.Z → X+1.0.0, then changelog
uv run poe changelog      # Regenerate CHANGELOG.md with git-cliff
```

`CHANGELOG.md` is generated, so do not edit it by hand. git-cliff (pinned in `.mise.toml`, configured in `cliff.toml`) reads the commit titles on `main`, which are the squash-merged PR titles. It shows only `feat`, `fix`, `perf` and `refactor` commits and breaking changes (`!`). The PR title is the changelog entry, so write it for users of the SDK. `poe release` names its PR after the first `feat`, `fix`, `perf` or `refactor` commit on the branch, because the changelog leaves out a `release:` title. The release-branch commits stand in for the PR until it merges. After the merge, the next run uses the PR title. Run the version task after you commit the change, so the commits are in the new section. History starts after v2.1.4.

### Release

Merging a PR that changes the version publishes it to PyPI. No step after the merge is manual.

```bash
git switch -c release-X.Y.Z origin/main
uv run poe version-patch       # or version-minor / version-major
uv run poe release             # test-all, commit the bump, push, open the release PR
gh pr merge --auto --squash    # merge once the required checks pass
```

What happens next:

1. CI runs `lint` and `test` on the PR. With auto-merge on, GitHub merges it when they pass (no review needed).
2. On the push to `main`, CI runs `lint` and `test` again, then the `release-tag` job. It reads the version from `pyproject.toml` and, if `v<version>` doesn't exist, creates that tag with the autofix app's token. If the tag exists, it does nothing.
3. The tag starts `publish.yml`. It checks that the tag's commit is on `main` and that the tag matches the version, then builds and publishes to PyPI through OIDC trusted publishing.

Check it worked: `gh run list --workflow publish.yml -L 1`, then https://pypi.org/project/bunny-cdn-sdk/.

Any PR that changes the version releases when it merges, and code PRs carry a version bump and are auto-merged by default, so a green code PR is a release. To hold one, leave auto-merge off (`gh pr merge --disable-auto`).
Run `release` on a release branch, not `main`: the prek hook blocks commits to `main`. Only the repo owner and the app can create `v*` tags.
`release` refuses if `pyproject.toml` is unchanged, and it does not tag.

If the `release-tag` job didn't tag (the app isn't set up, or the run failed), tag by hand:

```bash
git switch main && git pull
uv run poe release-tag    # tag vX.Y.Z on main and push it: this publishes to PyPI
```

`release-tag` refuses unless you are on `main` with a clean tree, `HEAD` equals `origin/main`, and the tag does not exist yet. It then pushes `vX.Y.Z`, which triggers `publish.yml`.

### API specs
```bash
uv run poe api-specs        # Fetch Bunny's OpenAPI specs into docs/apis/, print added/changed/removed, then run api-types
uv run poe api-specs-check  # Fetch and compare only; exit 1 if anything changed upstream
uv run poe api-types         # Regenerate src/bunny_cdn_sdk/models/ (TypedDicts) from docs/apis/; api-specs runs this too
uv run poe api-types-check   # Exit 1 if the generated models are out of date
```

`tools/fetch_api_specs.py` finds the specs listed in Bunny's docs index (https://bunny.net/docs/_llms/api-reference.txt), so new APIs are picked up automatically. Specs Bunny publishes but leaves out of the index (currently the Partner Portal spec) are listed in `EXTRA_URLS`.
Specs are saved as gzipped, pretty-printed JSON (`docs/apis/<name>.json.gz`, about 140 KB total instead of 1.6 MB). Gzip is written with `mtime=0`, so the same content always produces the same bytes.
`docs/apis/manifest.json` (uncompressed) records each spec's source URL, `info.version`, path count and a SHA-256 of the key-sorted JSON. A spec file is rewritten only when that hash changes.
For readable `git diff` output on the `.gz` files, run once per clone: `git config diff.gzip.textconv "gzip -dc"`.
Bunny often leaves `info.version` unchanged when a spec changes, so compare hashes rather than versions; use `git diff docs/apis/` to see what changed.

## Pre-commit Hooks (prek)

Configuration is in `.pre-commit-config.yaml` (pre-commit format, so Dependabot bumps hook `rev`s weekly after a 3-day cooldown; local hooks are skipped).

**Code Quality (ruff):** `ruff check --fix`, `ruff format`. Local hooks that run `uv run ruff`, so the version is the one in `uv.lock`

**File Validation:** `check-json`, `check-toml`, `check-yaml`, `check-xml`, `check-vcs-permalinks`, `check-symlinks`, `destroyed-symlinks`, `mixed-line-ending` (LF)

**Security / Safety:** `detect-private-key`, `check-merge-conflict`, `no-commit-to-branch` (blocks direct commits to `main`), `uv-audit` (`uv audit --locked` when `uv.lock`/`pyproject.toml` change; needs network, and uv's audit command is still experimental)

**GitHub config:** `check-dependabot`, `check-github-workflows` (schemas), `jactionlint` (workflow lint; `default` profile, config in `.github/jactionlint.yaml`), `zizmor` (Actions security audit, offline; config in `.github/zizmor.yml`). Both accept the 3-day Dependabot cooldown, which matches `exclude-newer`. jactionlint must be on PATH: it is pinned in `.mise.toml` (`mise install`), and CI installs it with `jdx/mise-action`

```bash
uv run prek run                # Staged files only (what git hooks run)
uv run prek run --all-files    # All files (what test-lint runs)
uv run prek list               # List configured hooks
uv run prek install            # Install the git pre-commit hook
```

`prek` is a dev dependency, so `uv run prek` works without a separate install.

## GitHub Actions Workflows

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `ci.yml` | Push/PR to `main` | `autofix` job (PRs from this repo, not Dependabot; needs the autofix app below): runs `lint-fix` and commits any changes to the PR branch with the app's token through the GitHub API (a verified commit), which starts CI on that commit; fork PRs get the diff in the `lint` job log instead. `lint` job (3.12): `test-lint-check`, `test-type`, `api-types-check`, non-blocking `test-audit`. `test` job (matrix 3.12–3.15): `test-pytest`. `release-tag` job (push to `main`, after `lint` and `test`): when the version has no `v<version>` tag, creates it with the app's token, which starts `publish.yml` |
| `publish.yml` | Push of a `v*` tag (CI's `release-tag` job, or `poe release-tag`) | Check the tag is on `main` and matches the version, build, publish to PyPI via OIDC trusted publishing |
| `api-specs.yml` | Weekly (Monday) and manual | `uv run poe api-specs-check`: fails when Bunny's published specs differ from `docs/apis/`; then run `api-specs` locally |

All actions are pinned to commit SHAs. `jactionlint` (a prek hook) checks the workflows with its `default` profile; `.github/jactionlint.yaml` keeps the Dependabot cooldown at 3 days to match `[tool.uv] exclude-newer`. To update the pins, run `uv run poe deps-bump` (see [Dependency updates](#dependency-updates)). To only see the changes, run `jactionlint update --diff --freeze`.

## Repository security settings

These live in GitHub's settings, not in the repo; this list is the record. Check them with `gh api repos/yolabingo/bunny-cdn-python-sdk` and the endpoints below.

| Setting | Value |
|---|---|
| Rulesets: `main` | No deletion or force push; signed commits; changes through a PR (no approval needed); required checks `lint` and `test (3.12)`–`test (3.15)` from GitHub Actions; no extra approval for unattributed (bot) commits. Updates are not restricted, so a PR merges once the checks pass: `gh pr merge --auto --squash` (or `--merge`) needs no human merge. Only collaborators with write access (today just the owner) can merge or enable auto-merge |
| Rulesets: `release tags` | `refs/tags/v*` can't be created, moved or deleted except by an admin or the autofix app (bypass), so `GITHUB_TOKEN` can't publish a release |
| Environment `pypi` | Deploys only from `v*` tags |
| Actions | Only GitHub-owned actions plus `astral-sh/setup-uv`, `jdx/mise-action`, `pypa/gh-action-pypi-publish`; every action must be pinned to a full commit SHA; workflow token read-only by default and may not approve PRs; outside contributors' runs need approval |
| Code security | Secret scanning with push protection, Dependabot alerts and security updates, CodeQL default setup (`actions`, `python`), private vulnerability reporting ([SECURITY.md](../SECURITY.md)) |

### Autofix GitHub App

The `autofix` job pushes with a GitHub App token, not `GITHUB_TOKEN`: a `GITHUB_TOKEN` commit starts no workflow run, so the required checks would never run on the fixed commit. Until the app is set up, the job is skipped. One-time setup:

1. Create a GitHub App (Settings → Developer settings → GitHub Apps → New): any name, homepage the repo URL, **Webhook off**, repository permission **Contents: Read and write** (Metadata: read is added automatically), "Only on this account".
2. Generate a private key, and note the app's **Client ID**.
3. Install the app on this repository only.
4. Store them: `gh variable set AUTOFIX_APP_CLIENT_ID --body <client id>` and `gh secret set AUTOFIX_APP_PRIVATE_KEY < key.pem`; then delete the local key file.
5. For automatic releases, add the app to the `release tags` ruleset's bypass list (Settings → Rules → Rulesets → release tags → Bypass list → Add bypass → the app, "Always allow").

The app gets no bypass on the `main` ruleset: it can write PR branches, never `main`. It is a bypass actor on the `release tags` ruleset, so CI's `release-tag` job can create `v*` tags; anyone holding its private key can therefore publish a release.

Adding a third-party action means adding it to the allowed list (`actions/permissions/selected-actions`) as well as pinning it. Renaming a CI job means updating the `main` ruleset's required checks.

## Coverage Reports

```bash
uv run poe test-cov
open htmlcov/index.html  # macOS
```

## Troubleshooting

### "command not found: uv"
Install: https://github.com/astral-sh/uv

### `ty` reports `Cannot resolve imported module cyclopts`
The CLI extra isn't installed. Run `uv run poe install-deps`.

### prek reports `jactionlint` not found
The jactionlint hook needs the binary on PATH. Run `mise install` (it is pinned in `.mise.toml`).

### Lock file conflicts
Take either side of `uv.lock`, then regenerate it without upgrading anything:
```bash
uv lock
```
