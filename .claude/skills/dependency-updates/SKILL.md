---
name: dependency-updates
description: Routine maintenance for the bunny-cdn-sdk repo. Bump dependencies and tool pins (uv.lock, prek hooks, GitHub Action SHAs, mise tools, uv), then apply Bunny API spec changes to the SDK (new endpoints, new fields, removed or renamed types). Use when the user asks to "update deps", "bump versions", "check for Bunny API changes", "refresh the specs" or do routine maintenance, or when a Dependabot PR or api-specs.yml fails. At the end, the skill records what it learned.
---

# Dependency and Bunny API updates

This procedure has two parts: Part A (dependencies) and Part B (the Bunny API). Do the two parts on one branch.

Use the poe tasks and the local tools. Do not search the web for a version that a local tool can find. For poe rules, see the `poe-tasks` skill.

## Part A: Dependencies

1. Bump all the versions that a tool can bump:
   ```bash
   uv run poe deps-bump
   ```
   For the steps, read the `deps-bump` task in `pyproject.toml`. The task obeys the pyproject bounds and the 3-day cooldown, but mise tools have no cooldown.

   A second run of the task makes no changes. Read `git diff` after the task.

   If the task bumps git-cliff, run `uv run poe changelog`. Make sure that `CHANGELOG.md` does not change. If it changes, examine the git-cliff release notes and correct `cliff.toml`.
2. Do a check for a new uv minor version. The task does not bump the minor version.
   1. Compare `mise latest uv` with the `uv` pin in `.mise.toml`.
   2. If the minor version is newer, read the release notes: `gh release view <version> -R astral-sh/uv`.
   3. Search the repo for each item that the notes change. Examples: `UV_*` variables, flags, `exclude-newer`, `native-tls`, `uv_build`.
   4. Make sure that the release is a minimum of 3 days old. This is the repo cooldown.
   5. Make sure that `uv_build` at the same version is on PyPI.
   6. Change the `uv` pin in `.mise.toml` and the `uv_build>=X,<Y` bound in `[build-system]` together.
3. Do not change a lower bound in `pyproject.toml` by hand. Use `uv add 'pkg>=X.Y'`. Raise a bound only when the code needs the newer version.
4. Do not change the Python versions (the `ci.yml` matrix and `.python-version`) unless the user asks.
5. Do the checks with the uv version that mise pins. Do not use a different `uv` on PATH (see Lessons). `test-all` also runs `uv audit`, because the prek hooks include it:
   ```bash
   mise install
   mise exec -- uv run poe test-all
   ```
6. A change to dependencies only does not change `src/bunny_cdn_sdk/`. Do not bump the package version for it.

## Part B: Bunny API

1. Get the specs and make the models again:
   ```bash
   uv run poe api-specs
   ```
   The task shows the specs that changed. It also writes `src/bunny_cdn_sdk/models/` again.
2. Find the changes:
   ```bash
   uv run python .claude/skills/dependency-updates/scripts/spec_diff.py [REF] [spec ...]
   git diff src/bunny_cdn_sdk/models/
   ```
   The script shows the operations that were added or removed. It also shows the operation fields that changed, with a count, and the schema properties that changed. REF is `HEAD` if you do not give it. After you commit the specs, use `origin/main` as REF.
3. Sort the changes:
   - The SDK has clients for these specs only: `core`, `shield`, `logging`, `storage`, `partner`. For a change to a different spec, keep the new spec file and do nothing more. Do not add a new client unless the user asks.
   - A change to `description`, `security` or `summary` only needs no SDK change.
   - For a new field on a schema, the new TypedDicts already include the field. Find the CLI commands that use the model: `grep -rn <Model> src/bunny_cdn_sdk/cli`. If a command has a fixed list of options, ask the user if they want an option for the field.
   - For a removed or renamed type, run `uv run poe test-type`. Correct each annotation that it shows.
   - For a new operation in a spec that has a client, add a method. Use step 4.
4. Add a method. The example is `resolve_dns_zone` for `GET /dnszone/resolve`.
   1. In `src/bunny_cdn_sdk/<client>.py`, put the method near the related methods. Use `self._json(METHOD, f"{self.base_url}/path", params=..., json=..., expect=<ResponseModel>)`.
   2. Write a Google-style docstring.
   3. Import the models from `bunny_cdn_sdk.models.<spec>`. Get the request and response type names from `OPERATIONS` in the generated module.
   4. Add a row to the endpoint table in `tests/test_<client>.py`. The row has a lambda, the method, the path, the query parameters and the body.
   5. Add a row to the client table in `docs/DESIGN.md`. The API-fidelity rule in CLAUDE.md requires this row.
   6. Add a CLI command in `src/bunny_cdn_sdk/cli/` only if the user asks. Then run `uv run poe cli-docs` and update the `bunnycdn-cli` skill.
   7. If you add or change a log event, update `docs/LOGGING.md` and the logging skill.
5. Do the checks: `mise exec -- uv run poe test-all`. Do not run the smoke tests unless the user asks.
6. Bump the package version. Any change to `src/bunny_cdn_sdk/` needs one bump, and new generated models are such a change.
   - Put the bump in its own `chore: release vX.Y.Z` commit. The version task also writes `CHANGELOG.md`. Include that file in the commit.
   - Use `version-minor` for a new method. Use `version-patch` for a correction or a change to types only.
   - Bump from the version on `origin/main`.

## End: Commit, PR and skill update

1. Sign all commits. Each line of `git log --format='%h %G? %s' origin/main..HEAD` must show `G`.
2. Open the PR. Then enable auto-merge with `gh pr merge --auto --squash`. Do not enable it if the user wants to hold the PR.
3. Update this skill on the same branch before you stop:
   - If a step failed, surprised you, needed a manual action or was not necessary, correct the step.
   - If a tool can do a manual check, add the check to `deps-bump`.
   - Add a dated line to Lessons for each other fact that you learned.
   - Remove a lesson when a step includes it.
   - Keep this file short. Replace text. Do not only add text.

## Lessons

- 2026-12-21: In some shells, the `uv` on PATH is an old mise install path, not the shim. Then `uv --version` does not agree with `.mise.toml`. Use `mise exec -- uv ...` for each command that writes `uv.lock`. uv 0.14 writes lockfile revision 5, and older uv versions do not keep a newer revision correctly.
- 2026-12-21: When the hooks are current, `prek autoupdate` shows no output.
- 2026-12-21: `mise upgrade --bump uv@prefix:0.13` writes `prefix:0.13` in the config, also with `MISE_PIN=1`. For this reason, `deps-bump` uses `mise use uv@$(mise latest uv@<minor>)`.
- 2026-12-21: Most spec changes are to `security` (a new `bearer` scheme) and to descriptions. A change to an enum description (for example, `OriginType` gets `8 = Stream Library`) changes the spec but not the generated models.
