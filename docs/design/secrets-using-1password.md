---
topics: ["secrets", "1password", "env-vars", "flexquery", "setup"]
code_dirs_or_files: ["src/utils/env_vars.py", "scripts/manage_flex_tokens.py"]
description: Secret handling with the 1Password CLI — op:// references in env files, when op run is needed versus self-resolving env_vars readers, and encrypted FlexQuery tokens.
---

# 1Password Integration

This project uses [1Password CLI](https://developer.1password.com/docs/cli/) (`op`) to manage secrets in `.env` files.

## How it works

Environment files (`.env.dev`, `.env.prod`) can contain a mix of plain values and 1Password secret references. A secret reference uses the `op://` URI format:

```text
op://Vault/Item/Field
```

For example:

```bash
# Plain value
DB_HOST=127.0.0.1

# 1Password reference — resolved at runtime by `op run`
DB_PASSWORD=op://ngtrader_dev/database/password
```

When you run a command with `op run --env-file=<file>`, the 1Password CLI:

1. Reads the env file
2. Resolves any `op://` references to actual secret values
3. Injects them as environment variables into the subprocess

## Prerequisites

1. Install the [1Password CLI](https://developer.1password.com/docs/cli/get-started/install/)
2. Sign in: `op signin`

## Usage

### Running scripts with resolved secrets

```bash
# Dev
op run --env-file=.env.dev -- uv run python scripts/setup_db.py --env dev

# Prod
op run --env-file=.env.prod -- uv run python scripts/setup_db.py --env prod
```

Only `task api`, `task worker:jobs`, and `task worker:orders` embed `op run` internally — run those directly without wrapping. `task migrate`, `task migrate:down`, `task migrate:new`, and `task validate` load the env file themselves but do not wrap `op run`, so prefix them with `op run --env-file=.env.dev -- ...` if the env file has `op://` references.

### Running without 1Password (plain dotenv only)

If you don't need 1Password resolution (e.g., no `op://` refs in your env file), you can run scripts directly:

```bash
uv run python scripts/setup_db.py --env dev
```

Note: this only leaves `op://` values as literal strings for vars read via raw
`os.environ.get` (`DB_HOST`/`DB_PORT`/`DB_USER`/`DB_PASSWORD`/`DB_NAME`).
Vars read via `get_str_env`/`get_int_env` (`src/utils/env_vars.py`) — e.g.
`BROKER_TWS_PORT`, `FLEX_TOKEN_ENCRYPTION_KEY`, `TRADEBOT_LLM_API_KEY`, `OPENAI_API_KEY` — self-resolve `op://`
references by shelling out to `op read` directly, as long as the `op` CLI is
installed and signed in, even without `op run`.

## Code pattern

Use `load_dotenv` **without** `override=True` so it only fills in variables that aren't already set. This way, `op run` can inject resolved secrets first, and dotenv won't overwrite them:

```python
from dotenv import load_dotenv

load_dotenv(".env.dev")  # no override — respects existing env vars
```

## Adding new secrets

1. Add the variable to `.env.example` as a template
2. Add the plain or `op://` value to `.env.dev` and `.env.prod`
3. Access it in code with `os.environ.get("VAR_NAME")`

## Which vars need `op run`

`load_dotenv` yields the literal `op://` string; vars read through raw `os.environ`
need `op run` to resolve them at exec time:

```bash
op run --env-file=.env.<env> -- uv run python scripts/<script>.py
```

Vars read through `src/utils/env_vars.py` — `FLEX_TOKEN_ENCRYPTION_KEY`,
`BROKER_TWS_PORT`, `TRADEBOT_LLM_API_KEY`, the `DB_*` connection settings in
`src/db.py`, and `API_BASE_URL` — self-resolve `op://` and need no wrapper.
Migrations are exempt (plain `DB_*` vars; see
[contributing/database-migrations.md](../contributing/database-migrations.md)).

## FlexQuery tokens

IBKR FlexQuery tokens are **not** environment variables. They live encrypted at rest
in the `flexquery_tokens` table; `FLEX_TOKEN_ENCRYPTION_KEY` is what decrypts them,
and a job payload cannot supply one. Manage them with `scripts/manage_flex_tokens.py`.
