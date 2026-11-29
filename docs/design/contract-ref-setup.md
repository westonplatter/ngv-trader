---
topics: ["contracts", "security-master", "contract-sync", "agent-tools", "jobs"]
code_dirs_or_files:
  [
    "src/models.py",
    "src/services/contract_sync.py",
    "src/services/contract_lookup.py",
    "src/api/routers/contracts.py",
    "src/services/tradebot_agent.py",
  ]
description: Local cache of IBKR contract details — contracts table schema, the contracts.sync job, and DB-first agent lookup that queues a contracts.sync job on a miss.
---

# Contract Reference (SecRef) Setup

## Purpose

The `contracts` table acts as a local cache of IB contract details (a "SecRef" or security reference). It stores qualified contract metadata so that the tradebot agent and other services can look up contracts from the database without connecting to IBKR directly.

This enforces the **agent-IB boundary**: the LLM agent reads contracts from DB and enqueues jobs; only workers talk to IBKR. A lookup that misses the DB queues a `contracts.sync` job rather than connecting to TWS — see "How the Agent Uses Contracts" below.

## Table: `contracts`

Model: `ContractRef` in `src/models.py` (named `ContractRef` to avoid collision with `ib_async.Contract`).

### Columns

| Column              | Type        | Nullable   | Description                                                                                               |
| ------------------- | ----------- | ---------- | --------------------------------------------------------------------------------------------------------- |
| `id`                | int         | PK         | Auto-increment primary key                                                                                |
| `con_id`            | int         | no, unique | IB contract ID (globally unique in IB)                                                                    |
| `symbol`            | str         | no         | e.g. "CL", "AAPL", "SPY"                                                                                  |
| `sec_type`          | str         | no         | "FUT", "STK", "OPT", "FOP"                                                                                |
| `exchange`          | str         | no         | "NYMEX", "SMART", "CBOE"                                                                                  |
| `currency`          | str         | no         | "USD"                                                                                                     |
| `local_symbol`      | str         | yes        | e.g. "CLK6", "AAPL"                                                                                       |
| `trading_class`     | str         | yes        | e.g. "CL"                                                                                                 |
| `contract_month`    | str         | yes        | "2026-04" (derived from expiry, FUT/FOP)                                                                  |
| `contract_expiry`   | str         | yes        | Raw IB `lastTradeDateOrContractMonth` (e.g. "20260420")                                                   |
| `multiplier`        | str         | yes        | "1000" (FUT), "100" (OPT/FOP), null (STK)                                                                 |
| `price_magnifier`   | int         | yes        | IBKR `priceMagnifier`; divisor for quoted price unit (e.g. 100 for grain futures). Treated as 1 when null |
| `strike`            | float       | yes        | OPT/FOP only                                                                                              |
| `right`             | str         | yes        | "C" or "P" (OPT/FOP only)                                                                                 |
| `primary_exchange`  | str         | yes        | For STK routing                                                                                           |
| `underlying_con_id` | int         | yes        | IBKR con_id of the underlying, for derivatives                                                            |
| `is_active`         | bool        | no         | `false` when contract is no longer returned by IB                                                         |
| `fetched_at`        | timestamptz | no         | When the contract was last synced from IB                                                                 |
| `created_at`        | timestamptz | no         | Row creation time                                                                                         |
| `updated_at`        | timestamptz | no         | Last update time                                                                                          |

### Days to Expiry

Days to expiry is **not stored** in the database. It is computed at runtime from the `contract_expiry` field using `days_until_contract_expiry()` from `src/services/cl_contracts.py`. This avoids stale values and eliminates the need to refresh a computed column daily.

### Indexes

- `(symbol, sec_type, is_active, contract_expiry)` — front-month lookups for futures
- `(symbol, sec_type, is_active, strike, right, contract_expiry)` — option chain lookups

### Multi-Asset Support

The table is designed to hold Futures, Equities, Options, and Future Options. All asset-class-specific fields (`contract_month`, `contract_expiry`, `multiplier`, `strike`, `right`, `primary_exchange`) are nullable so the same table works across sec_types.

## Contract Sync

### Service: `src/services/contract_sync.py`

`sync_contracts_with_ib(engine, *, ib, specs)`:

- Takes a connected `IB` (the worker borrows one from `IBSessionPool`) and calls `reqContractDetails()` for each spec
- Upserts rows into `contracts` by `con_id` (insert on conflict update)
- Marks contracts no longer returned for a spec as `is_active=false`

### Job Type: `contracts.sync`

Handled by `handle_contracts_sync()` in `src/workers/jobs.py` (the `scripts/work_jobs.py` entrypoint is a thin shim). Defaults to syncing CL futures from NYMEX. Payload can include custom specs:

```json
{
  "specs": [{ "symbol": "CL", "exchange": "NYMEX", "currency": "USD" }]
}
```

### Triggering a Sync

From the tradebot chat: the agent has an `enqueue_contracts_sync_job` tool.

From the CLI:

```bash
# The worker:jobs process must be running to execute the job
ENV=dev task worker:jobs
```

## Looking Up Contracts

`GET /api/v1/contracts/lookup?symbol=CL&sec_type=FUT` (`src/api/routers/contracts.py`)
is the REST entry point for resolving a symbol to `con_id`s, for example before
adding a watch-list instrument. Optional filters: `contract_month`, `contract_expiry`,
`strike`, `right`, `min_days_to_expiry` (defaults to `BROKER_CL_MIN_DAYS_TO_EXPIRY`).
It calls `find_contracts_with_fallback()`: a hit returns `contracts`, soonest expiry
first; a miss returns no contracts plus `pending_job_id` for the queued
`contracts.sync` job. Repeat the lookup once that job has completed.

## How the Agent Uses Contracts

1. User asks for contract info (for example front month or available expiries).
2. Agent calls `lookup_contract`, which reads active contracts from the `contracts`
   table via `find_contracts_with_fallback()` (`src/services/contract_lookup.py`).
   If the DB has no matching rows, that function enqueues one `contracts.sync` job
   (payload `{"specs": [{symbol, sec_type, exchange}]}`) and returns a pending result
   (`pending_job_id` plus a message) instead of contracts. The tool tells the user to
   check back shortly; once `worker:jobs` has completed the job, repeating the lookup
   finds the rows. This takes two steps; the API process never opens a TWS connection.
   The worker handler builds its contract from symbol, sec type, and exchange only, so
   a `strike`/`right` on the lookup is not passed through to the fetch.
3. `add_watch_list_instrument` behaves the same on a miss: it queues the sync job and
   adds nothing until the request is repeated.
4. If the user asks to track an instrument, agent can enqueue `watchlist.add_instrument` with resolved contract data.

Neither `src/services/tradebot_agent.py` nor `src/services/contract_lookup.py` imports
`ib_async`. All broker access (contracts, positions, trades, orders) goes through
`worker:jobs`.

## Key Files

| File                                                                     | Role                                                               |
| ------------------------------------------------------------------------ | ------------------------------------------------------------------ |
| `src/models.py`                                                          | `ContractRef` model                                                |
| `alembic/versions/20260220000000_add_contracts_table.py`                 | Migration (initial table)                                          |
| `alembic/versions/20260306090000_add_security_data_tables.py`            | Migration (adds `underlying_con_id`)                               |
| `alembic/versions/20260623232024_add_price_magnifier_to_contracts.py`    | Migration (adds `price_magnifier`)                                 |
| `alembic/versions/20260625083438_backfill_price_magnifier_for_cents_.py` | Migration (backfills `price_magnifier=100` for cents-quoted roots) |
| `src/services/contract_sync.py`                                          | IB -> DB sync logic                                                |
| `src/api/routers/contracts.py`                                           | `GET /contracts/lookup` (DB-first lookup, queues sync on a miss)   |
| `src/services/cl_contracts.py`                                           | Pure utility functions (expiry parsing, month formatting)          |
| `src/services/jobs.py`                                                   | Job type constants                                                 |
| `src/workers/jobs.py`                                                    | Job handlers (`contracts.sync`, sync, watchlist, market-data)      |
| `scripts/work_jobs.py`                                                   | `worker:jobs` entrypoint shim                                      |
| `src/services/tradebot_agent.py`                                         | Agent tools (reads DB, enqueues jobs, never touches IB)            |
