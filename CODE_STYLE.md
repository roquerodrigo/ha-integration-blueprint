# Code Style Guide

Style conventions for the `ha-integration-blueprint` project. Before committing,
run `uv run ruff format --check .`, `uv run ruff check .` and
`uv run mypy custom_components/integration_blueprint` — all must exit cleanly.
`uv run pytest` (with the 90 % coverage gate) follows.

**Always read this file before adding or restructuring code.**

## Language

- Code is written in **English**: file names, class names, function names,
  variable names, dictionary keys, identifier strings.
- The conversation language with the user can be Portuguese or anything else;
  it never decides what is committed to disk.
- **A country-specific repository speaks that country's language everywhere a
  human reads prose.** When `hacs.json` declares `country`, everything below is
  written in the language of that country (`["BR"]` → Brazilian Portuguese).
  Without `country` — or when the listed countries do not share a language —
  all of it stays English.
  - Documentation: README, `CONTRIBUTING.md`, `SECURITY.md`, every other
    Markdown doc, docstrings and code comments.
  - Git history: commit subjects and bodies, PR titles and descriptions.
  - Releases: release notes and `CHANGELOG.md`, including the section headings.
  - Public communication: issues, issue and PR comments, review comments,
    discussions, the issue templates and the PR template under `.github/`.
  - Repository metadata: the GitHub description, and `description` in
    `pyproject.toml`.
- **Code stays English regardless of `country`**: the language of the prose
  never leaks into identifiers, file names, branch names, keys or log
  messages. Whatever a tool parses is code too: the Conventional Commits type
  and scope (`feat(sensor): adiciona a bandeira tarifária`), the
  `BREAKING CHANGE:` footer, workflow and job ids, labels. `translations/en.json`
  is still required next to the country's locale.
- **Native domain terms keep their original language, in code and in prose.**
  They are the ubiquitous language shared with the users and with the upstream
  service, and a translation only forces everyone to map it back: write
  `bandeira_tarifaria`, `unidade_consumidora`, `cep`, `Linha`, not
  `tariff_flag`, `consumer_unit`, `zip_code`, `Line`. Everything around the
  term is English (`fetch_bandeira_tarifaria`, `UnidadeConsumidoraSensor`).
  Identifiers drop diacritics (`estacao`); prose and translated strings keep
  them (`estação`).
- User-facing strings live in `custom_components/integration_blueprint/translations/{en,pt-BR}.json`
  only — never hardcoded in Python.

## File organization

- **The root of the integration holds only the modules Home Assistant looks up
  by name** (`__init__.py`, `config_flow.py`, `diagnostics.py`, `repairs.py`),
  plus `const.py`. Everything else lives in a package named after its concept:

  | Package | Holds |
  |---|---|
  | `api/` | `client.py`, `parsers/` (payload to model) and `exceptions/` |
  | `coordinators/` | one coordinator per file |
  | `entities/` | the base entities |
  | `flows/` | the options flow and one form schema builder per file |
  | `models/` | the data types, grouped by subject (`config/`, `diagnostics/`, `post/`) |
  | `services/`, `storage/` | one action handler or one `Store` per file, when there are any |
  | `sensor/`, `switch/`, ... | one entity per file, and `__init__.py` with `PARALLEL_UPDATES` and `async_setup_entry` |

- **One top-level class per file, with no exceptions**: entities, models,
  TypedDicts, enums and exceptions. A platform is a package even with a single
  entity.
- Group by concept, then by kind. Split a package that starts to mix two
  subjects, and do not repeat its name in the files inside it.
- A package re-exports in `__init__.py` what the outside uses.
- A helper function lives in the file of the class that uses it, or in a file
  named after what it does. `type` aliases live next to the model they
  describe; the JSON ones are in `models/json_types.py`.
- **`__init__.py` of the integration package** wires `async_setup_entry`,
  `async_unload_entry`, `async_remove_config_entry_device` and nothing else.

## Models

- A model is a **clean value**: `@dataclass(frozen=True, slots=True)` with
  fields, and at most properties that only read them.
- No conversion inside it (`from_api`, `to_dict`), no I/O and no Home Assistant.
  A parser in `api/parsers/` turns the payload into the model, checks its types
  and raises `IntegrationBlueprintApiClientError` on a surprise. A missing value
  is `None`, never 0 or an empty string.
- `TypedDict` only for what really is JSON: the entry data, the options and the
  diagnostics.

## Entities: one class per entity

- **One class per entity.** Every entity gets its own dedicated class — never
  share a generic class parameterized by an `EntityDescription` subclass with
  callable fields like `value_fn` or `action_fn`. Encode the entity's behaviour
  directly in its class via `@property` and class-level `_attr_*` constants.
  - Don't write an `<DOMAIN><Platform>Description` subclass with a
    `value_fn` / `action_fn` field.
  - Do write `<DOMAIN><Name><Platform>` (e.g. `IntegrationBlueprintStatusSensor`,
    `IntegrationBlueprintCancelButton`, `IntegrationBlueprintDoorBinarySensor`).
- The reason: each entity is a discrete contract; mixing them through a
  generic class hides the contract behind indirection and discourages per-entity
  refinement (icons, state attributes, custom logic).
- **Everything that describes an entity is declared in its class**, the icon
  included: `_attr_icon` when it is fixed, an `icon` property when it follows
  the state. Only names and state labels live elsewhere, in `translations/`,
  because each language has its own. An `icons.json` exists only when the
  integration has actions, triggers or conditions, whose icons Home Assistant
  reads from there.

## Naming

- Public classes are prefixed with `IntegrationBlueprint` (rename to
  `<YourDomain>` when forking).
- Concrete platform entities end with the entity type:
  `IntegrationBlueprintSensor`, `IntegrationBlueprintBinarySensor`,
  `IntegrationBlueprintSwitch`.
- Exception classes end with `Error`: `IntegrationBlueprintApiClientError`,
  `…CommunicationError`, `…AuthenticationError`.
- Private attributes / functions are prefixed with `_`.

## Typing

**Strict typing. No generics, no `Any`.** Mypy (`uv run mypy custom_components/integration_blueprint`) enforces this.

Banned: `typing.Any`, `object` as a value type, bare `dict` / `list` / `tuple` /
`set`, `dict[str, Any]`, `Mapping[str, Any]`.

Required:

- Frozen dataclasses for the models and `TypedDict` for persisted JSON (see
  "Models").
- Named `type` aliases for recursive / shared shapes — `JsonPrimitive`,
  `JsonValue`, `JsonObject` in `models/json_types.py`.
- `frozenset[str]` / `tuple[str, ...]` for fixed string collections.
- `cast("TypedDictName", value)` at HA framework boundaries that hand us a
  permissive type (e.g. `entry.data` is `MappingProxyType[str, Any]`).

When narrowing an HA-provided callback signature (e.g. `async_step_user`),
mypy reports `[override]` (Liskov violation). Add `# type: ignore[override]`
with a one-line comment explaining the deliberate narrowing — see
`config_flow.py` for the canonical example.

## Properties and `__init__`

- **A fixed value is an `_attr_*` constant of the class; a value that can change
  is a `@property`.** `translation_key`, `icon`, `device_class`, units and `options` are
  constants. `unique_id`, `device_info`, `available` and the state are
  properties. `sensor/title_sensor.py` is the example.
- **Never assign `_attr_*` in `__init__` or in a method.** State the entity owns
  itself is a private field read by a property.
- When the body of `__init__` would only call `super().__init__(...)`, omit
  `__init__` entirely and let Python inherit the parent.

## Imports

- No `from __future__ import annotations`. Python 3.14 evaluates annotations
  only when they are read, so a name imported under `TYPE_CHECKING` needs no
  quotes. Quotes remain in `cast("Name", value)` and in the brackets of a base
  class.
- Relative imports (`from .module import …`, `from ..models import …`) are the
  convention, and `TID252` is ignored for the whole project.
- Move type-only imports into a `TYPE_CHECKING` block (Ruff `TC001`/`TC003`).
- `noqa` comments are reserved for unavoidable framework constraints (e.g.
  `# noqa: ARG001` for HA-framework callback parameters that must exist but go
  unused). Document the reason inline if non-obvious. Never silence to "make
  ruff happy" — fix the underlying code.

## Docstrings

- Every public class, function, method (including `@property`) and `__init__`
  has a docstring. Ruff enforces this via `D102`/`D107`.
- A single sentence is usually enough. Describe the *contract* or the *why*,
  not the obvious implementation.
- Module-level docstring at the top of every `.py` file.
- Avoid restating the type — the signature already does that.

## Comments

- Default to **no comments**. Add one only when the *why* is not obvious from
  the code: a hidden constraint, a workaround, a subtle invariant, or a
  deliberate type-system override.
- Never describe *what* the code does — well-named identifiers handle that.
- **No section dividers** like `# --- API payloads ---` to group related
  declarations. If a file has so many sections that you feel the need for
  visual separators, split it into multiple files instead.

## Logging

- Each module uses the package-level `LOGGER` from `const.py`
  (`LOGGER: Logger = getLogger(__package__)`); never call `logging.getLogger(...)`
  ad-hoc.
- Use **lazy `%`-formatting**, never f-strings — they force string interpolation
  even when the level is filtered:

  ```python
  LOGGER.warning("Refresh failed: %s", exception)   # ✓
  LOGGER.warning(f"Refresh failed: {exception}")    # ✗
  ```

- Levels:
  - `debug` — successful fetch summaries, every-poll diagnostics.
  - `info` — one-shot lifecycle (setup complete, reauth flow started).
  - `warning` — recoverable failures (transient API error, falling back).
  - `error` / `exception` — unrecoverable in current cycle; pair `exception`
    with caught exceptions inside `except` blocks for full tracebacks.
- Never log secrets (`token`, `password`, `key`, full headers). The
  `Coordinator → UpdateFailed` mapping should swallow the original exception's
  string form when it could expose them.

## Error messages

- Format: `"Failed to <verb> <object>: <cause>"` where `<cause>` is the
  exception or a short reason. Keep them short and grep-able.
- Pre-validate inputs before the network call so user-facing errors point at
  the bad input, not a downstream traceback. `config_flow._async_validate` is the
  place for those checks; the blueprint's sample credentials have none, so it
  only maps the API client's exceptions to form errors.
- Custom exceptions get the same hierarchy:
  `IntegrationBlueprintApiClientError` (base) → `…CommunicationError` (timeout,
  connection, DNS) and `…AuthenticationError` (401/403). Wrap raw upstream
  errors at the API client boundary; everything above only catches the
  custom hierarchy.

## Coordinator and runtime data

- All API state flows through `entry.runtime_data: IntegrationBlueprintData`
  (`models/runtime_data.py`). Never store integration state in `hass.data` — `runtime_data` is
  auto-discarded on unload, the legacy `hass.data[DOMAIN][entry_id]` pattern is
  not.
- The coordinator is typed as `DataUpdateCoordinator["IntegrationBlueprintPost"]`
  (or whatever your real model is). `_async_update_data` returns the model.
- Use `await coordinator.async_config_entry_first_refresh()` during
  `async_setup_entry` (not `async_refresh()`) — a failed first refresh raises
  `ConfigEntryNotReady` and HA retries with backoff automatically.
- Pass `always_update=False` to the coordinator: a frozen dataclass compares by
  value, so HA skips listener callbacks and state writes when the data
  hasn't changed.
- Use `self.async_contexts()` inside `_async_update_data` to scope API work to
  the entities currently subscribed — disabled entities shouldn't drive
  network calls.
- Error mapping inside `_async_update_data`:
  - Communication errors → serve the last known data while the outage is
    shorter than `FAILURE_GRACE_PERIOD` (five minutes, `timedelta(0)` opts
    out), then `raise UpdateFailed` with a `translation_key`. Pass
    `retry_after=<seconds>` when the upstream signals an explicit backoff (e.g.
    HTTP 429 `Retry-After`).
  - Authentication errors → `raise ConfigEntryAuthFailed(...)` — HA cancels
    further updates and starts the `SOURCE_REAUTH` flow.
  - Never let raw upstream exception strings reach `UpdateFailed` when they
    could carry tokens; convert to a sanitized message at the API client.

## Config / options / repairs / diagnostics

- `config_flow.py` carries `user`, `reauth`, `reauth_confirm` and `reconfigure`
  steps, all sharing one `_async_validate` helper and the schema builder in
  `flows/credentials_schema.py`.
- `flows/options_flow.py` holds the single `IntegrationBlueprintOptionsFlow`
  class, an `OptionsFlowWithReload`. New options keys go into the
  `IntegrationBlueprintOptionsData` TypedDict in `models/config/options_data.py`.
- `repairs.py` exposes `async_create_fix_flow`. Sample helpers like
  `async_raise_deprecated_api_issue` show how to register issues from anywhere
  in the integration.
- `diagnostics.py` returns `IntegrationBlueprintDiagnosticsPayload`. Sensitive
  keys go into the `TO_REDACT: frozenset[str]` constant. The entry title is
  left out, because it is the username.

## Translations

- Two locales: `en.json` and `pt-BR.json`. `tests/test_translations.py`
  parametrizes over every locale and fails if their nested key sets diverge.
- Issue strings live under `issues.<issue_id>`; options strings under
  `options.step.init.data`; flow strings under `config.step.<step_id>`;
  entity names under `entity.<platform>.<key>.name`; errors shown to the user
  under `exceptions.<key>.message`. Every form field has a `data_description`.

## HACS publishing requirements

[Home Assistant Autopilot](https://github.com/marketplace/actions/home-assistant-autopilot)
validates the repository shape on every push: `hassfest`, the catalog checks of
the [Home Assistant Marketplace](https://contributors.home-assistant.io/marketplace/),
`hacs.json` and the versions it declares. Every check must stay green:

- **One integration per repository**, located in `custom_components/<domain>/`.
- `manifest.json` must declare `domain`, `name`, `version`, `documentation`,
  `issue_tracker`, `codeowners`. The `version` key is **mandatory for custom
  integrations** (omit it in core integrations only) and must parse as
  `AwesomeVersion` — CalVer or SemVer.
- `manifest.json` also declares `integration_type`. JSON carries no comments,
  so the choice is recorded here: the blueprint ships `service` because one
  config entry of the sample integration represents an account on a cloud
  service — pick `device` when an entry is a single physical device, or `hub`
  when it is a gateway exposing several, and adjust per fork.
- `hacs.json` at the repo root pins the minimum HA core via the
  `homeassistant` key, always the latest release (see `CLAUDE.md`).
- `hacs.json` takes an optional `country` key — one ISO 3166-1 alpha-2 code or
  a list of them (`"country": ["BR"]`). A HACS user who sets a country in the
  HACS options stops seeing repositories tagged for other countries, while
  untagged repositories stay visible to everyone. The blueprint omits the key
  because the sample integration is not tied to a country; a fork sets it only
  when the device or service exists in specific countries, and prefers the list
  form so adding a country is a one-line diff.
- Brand assets live under `custom_components/<domain>/brand/` — `icon.png`,
  `logo.png` (+ `@2x` variants) and `icon.svg`. The blueprint ships **obvious
  `TODO` placeholders** (a slate box stamped `TODO / replace me`), not sample
  artwork: they keep the HACS `brands` check green while making it impossible to
  mistake them for the real brand. Replace every file per integration. Home
  Assistant 2026.3 and later serves this directory directly, so there is
  nothing to submit to `home-assistant/brands`.
- A `README.md` at the repo root is required; HACS and the Marketplace show it
  on the integration's page. Write it to the
  [README standard](docs/readme-standard.md).

[Release Autopilot](https://github.com/marketplace/actions/release-autopilot) tags a release each time the
release pull request merges into `main`; HACS surfaces the five most recent
GitHub releases to users, so keep the changelog grep-able.

## README

The README follows [docs/readme-standard.md](docs/readme-standard.md): the
section order, the header with the Marketplace exclusion markers, no
config-flow button, the Support text and the writing rules.

## Quality scale

- `quality_scale.yaml` is **optional** and the blueprint does not ship one. It
  is required only when `manifest.json` declares a `quality_scale` tier — and
  then every claim in it must be honest (`done` only when the rule is actually
  implemented; use `todo`/`exempt` otherwise).
- The goal is to apply the [Bronze/Silver/Gold rules](https://developers.home-assistant.io/docs/core/integration-quality-scale/)
  that are pertinent to the integration; Platinum is an aspiration, not a
  review gate.

## Pre-commit hooks

`pre-commit` is a dev dependency (`pyproject.toml`) and `.pre-commit-config.yaml`
runs ruff format, ruff check and mypy as **local hooks through `uv run`**, so
every commit uses the exact tool versions pinned in `pyproject.toml`/`uv.lock` —
the same ones CI resolves. Never switch these to mirrored hooks
(`ruff-pre-commit`, `mirrors-mypy`): a mirrored hook carries its own version
pin that silently drifts from the project's. Install once per clone:

```bash
pre-commit install
```

The hook runs the same lint gates as CI on every commit. Skip it only on
emergency `git commit --no-verify` and immediately re-run `scripts/lint` (or
the equivalent direct commands).

## Conventional commits

All commits follow [Conventional Commits](https://www.conventionalcommits.org/),
which Release Autopilot parses to bump the version and write the release notes
and `CHANGELOG.md`:

| Type | Meaning | Bump |
|---|---|---|
| `feat` | New feature | minor |
| `fix` | Bug fix | patch |
| `perf` | Performance improvement | patch |
| `deps` | Dependency bump | patch |
| `docs` | Documentation only | none |
| `refactor` | Refactor without behavior change | none |
| `test` | Test-only change | none |
| `ci` | CI / tooling change | none |
| `chore` | Anything else (rarely) | none |

- Subject line: imperative mood, lowercase, no trailing period.
- Use scopes when useful: `fix(sensor): map non-enum interface values to None`.
- A `BREAKING CHANGE:` footer (or `!` after type) bumps the major version.

## Linting and verification

- Ruff configuration lives in `pyproject.toml` (`[tool.ruff]`) with `select = ["ALL"]`.
- Mypy configuration lives in `pyproject.toml` (`[tool.mypy]`). Run both with
  `uv run ruff check .` and `uv run mypy custom_components/integration_blueprint`.
- After every change run `uv run ruff format --check .`, `uv run ruff check .`,
  `uv run mypy custom_components/integration_blueprint` and `uv run pytest`.
  Both gates mirror CI. `scripts/lint` is a thin wrapper that only chains
  these four commands — running it or running the commands directly is
  equivalent; the wrapper exists so CI, docs and local habits share one
  source of truth.
- Tests live in `tests/`, mirroring the production layout. The 90 % coverage
  gate (`pyproject.toml`, `[tool.pytest.ini_options]`) prevents untested code
  from sneaking in. When a test
  exercises a state that is impossible under the new types, update or remove
  it — never weaken the type to satisfy the test.
