# Repository Guidelines

Adhoc Scheduler is a Home Assistant custom integration for scheduling one-off
actions that persist across Home Assistant restarts.

## Project Layout

- `custom_components/adhoc_scheduler/`: Integration code.
- `scheduler.py`: Scheduling, execution, and persistence.
- `__init__.py`: Integration setup, services, and config-entry runtime data.
- `config_flow.py`, `sensor.py`, and `logbook.py`: Config flow and platforms.
- `services.yaml`, `strings.json`, and `translations/`: Service and UI text.
- `config/`: Local Home Assistant configuration.
- `scripts/`: Development and quality-of-life commands.

The project requires Python 3.13 or newer; see `pyproject.toml`.

## Development

- Set up the environment with `./scripts/setup`.
- Run local Home Assistant with `./scripts/develop`.
- Check lint without changing files with `ruff check .`.
- Run tests with `pytest`. Pytest is configured to discover tests under
  `tests/`; add focused tests when introducing behavior changes.

`scripts/lint` runs Ruff with `--fix`, so use it only when automatic fixes are
intended.

## Change Guidelines

- Follow Home Assistant async integration patterns and keep config-entry data
  typed through `AdhocSchedulerConfigEntry` and `entry.runtime_data`.
- Keep changes focused; preserve existing user changes and local Home Assistant
  data.
- When changing config-flow text, keep `strings.json` and
  `translations/en.json` consistent.
- Release version fields are managed by the release workflow; avoid changing
  them manually.
- Do not commit unless explicitly requested.
