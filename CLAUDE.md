# CLAUDE.md

Guidance for Claude Code (claude.ai/code) agents working in this repository.

## Always read `CODE_STYLE.md` first

Before creating, renaming or restructuring any file/class/function, **read [`CODE_STYLE.md`](./CODE_STYLE.md)**. It is the single source of truth for conventions: language, file organisation, naming, typing, properties vs `__init__`, imports, docstrings, comments, coordinator pattern, repairs/diagnostics layout, translations, lint workflow.

For what the template provides, how to start a new integration from it and the layout table, see [`README.md`](./README.md); development commands are in [`CONTRIBUTING.md`](./CONTRIBUTING.md), and the rules for a new integration's README in [`docs/readme-standard.md`](./docs/readme-standard.md).

This file deliberately avoids restating those rules — it only adds:

1. The verification workflow agents must run after every change.
2. The architectural reasoning that is not obvious from `CODE_STYLE.md` alone.
3. What "based on this blueprint" means for downstream repos.

## Template relationship

This repo is the scaffold other `ha-*` integration repos are created from via GitHub's "Use this template" button (see `README.md` → Starting a new integration). That copy is **one-time and one-directional**: once a repo is generated, it has its own `CLAUDE.md`/`CODE_STYLE.md`/CI and diverges immediately — there is no sync mechanism pulling blueprint changes into existing forks. A fix or convention change made here (e.g. a new `CODE_STYLE.md` rule, a CI job bump) only reaches already-forked repos if someone manually ports it over; treat this repo and its forks as independent once generated, not as a shared-source relationship.

## Verification workflow

**After every code change, always run lint then tests, in that order, before declaring the task done. Either run `scripts/lint` (a thin wrapper that only chains the four commands) or run them directly:**

```bash
uv run ruff format --check .
uv run ruff check .
uv run mypy custom_components/integration_blueprint
uv run pytest
```

- Lint runs `ruff format`, `ruff check` and `mypy` — all configured in `pyproject.toml`. Fix any failure and re-run before moving on.
- `pytest` enforces a **90 % coverage gate** (`--cov-fail-under` in `pyproject.toml`).

Both gates mirror CI (`.github/workflows/ci.yml`). Skip this only when the change literally cannot affect lint or tests (e.g., README-only edits).

## Home Assistant version

The repository always runs on the **latest stable** Home Assistant. Check PyPI and bump before any other change. The version is written in three places that must be equal, and `tests/test_versions.py` fails when they are not:

1. `pyproject.toml` `[dependency-groups] dev`: `homeassistant==<X.Y.Z>`.
2. The same group: `pytest-homeassistant[bluetooth]==<X.Y.Z>`. Home Assistant publishes the harness with its own version number. The `bluetooth` extra pins `habluetooth`, which the harness patches: without it, a new lock resolves an incompatible release and every test fails.
3. `hacs.json`: `"homeassistant": "<X.Y.Z>"`, the minimum HACS enforces.

`pytest` and `pytest-asyncio` are not pinned directly, because the harness pins them; `pytest-cov` is, because it does not.

## Conventions not obvious from the code

The integration follows the HA `DataUpdateCoordinator` pattern; the module-by-module layout is in `README.md`. A few choices are not evident from reading a single file:

- State lives on `entry.runtime_data` (auto-discarded on unload), **never** on `hass.data`.
- Each package re-exports in its `__init__.py` what the outside uses, and the rest of the code imports from the package. `models/` never imports `api/` or `coordinators/` at runtime, only under `TYPE_CHECKING`, which is what keeps the packages free of import cycles.
- There is no update listener. `IntegrationBlueprintOptionsFlow` extends `OptionsFlowWithReload`, and reauth and reconfigure reload through `async_update_reload_and_abort`; a listener next to them reloads the entry twice.
- Reauth is wired to fire when the coordinator raises `ConfigEntryAuthFailed`. Register Repairs issues (see the sample helper in `repairs.py`) from the coordinator/setup when you detect a recoverable problem; issue strings live under `issues.<issue_id>` in the translation files.
