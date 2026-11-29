---
title: Backend Python anti-pattern cleanup - Plan
type: refactor
date: 2026-11-27
---

# Backend Python anti-pattern cleanup - Plan

**Status:** IN PROGRESS. Items 1, 4, 5, 7, 8, 9, and 10 are done, and so are the `futures.py`
part of item 6, all three planned `trades.py` / `trade_groups.py` moves in item 6, and group 1 of item 11. Item 3 has
steps 1 and 2 of 3 done. Item 12 is out of scope. The rest are not started. Lite plan: it records
findings from one review pass of `src/`.
Line numbers and counts are from 2026-11-27 and are not re-verified here.
**Source:** a dignified-python review of `src/` (94 files, about 22k lines).
**Scope:** 12 findings, in three priority tiers. Each item can ship as its own PR.

## What is already good

No relative imports, no `os.path`, no `Optional`/`List` typing, no bare `except:`, no
`print`, no f-string logging, and no mutable default arguments. Do not churn these.

## High

### 1. Swallowed IBKR errors in order sync

**Done (2026-11-28).** By then the three blocks had become two helpers, `_trades_from` and
`_trades_from_async`, which already returned an `ok=False` flag so the reconcile sweep
skips a partial fetch. Both now take the call name and call `logger.exception` when a fetch
raises. They also log a warning when a fetch returns something other than a list. The catch
stays `except Exception`, as in the `intraday_sync_tws.py` example. ib_async raises
`ConnectionError`, `TimeoutError`, and its own internal errors, and the flag keeps the
fallback safe. Tests in `tests/test_order_sync_tws.py` cover the sync and async paths.

- `src/services/order_sync_tws.py:102-125`: three `except Exception` blocks `pass` or
  reset the result to `[]` around `reqAutoOpenOrders`, `reqAllOpenOrders`, and
  `reqCompletedOrders`. Nothing is logged.
- Risk: order sync reports success but has silently dropped orders.
- Fix: catch the narrowest ib_async/connection error, call `logger.exception` with
  the call name, and keep the fallback. Follow `src/services/intraday_sync_tws.py:173`,
  which already does this.
- Smallest, highest-value item. Do it first.

### 2. `getattr` duck typing on typed objects (214 calls)

- Concentrated in `trade_sync_tws.py` (46), `order_sync_tws.py` (45),
  `intraday_sync_tws.py` (38), and `market_data.py` (22).
- Example: `_fill_to_raw(fill: Any)` in `src/services/trade_sync_tws.py:36` reads
  `Fill`/`Execution` fields with `getattr(x, "field", None)`. A typo becomes `None`, and
  Pyright cannot catch it.
- Fix: type the parameters as the ib_async classes (`Fill`, `Execution`, `Trade`,
  `Ticker`), then use attribute access. For a real union, narrow it with `isinstance`,
  e.g. `src/api/routers/watch_lists.py:113-123` on
  `LatestFuturesOptions | LatestFutures`.
- Do it file by file when already editing the sync code. Coordinate with the ib_async
  v3 upgrade (`docs/plans/2026-11-19-001-chore-ib-async-v3-upgrade-plan.md`), which
  touches the same fields.

### 3. Untyped job payloads

**Design settled and tests added (2026-11-29).** Decisions:

- One Pydantic model per job type in `src/services/job_payloads.py`, with a registry keyed
  by job type. TWS models share a base whose `connection()` method replaces
  `TwsConnection.from_payload`. FlexQuery models share a base for the date window.
- `enqueue_job` validates every payload, so `POST /jobs` answers 400 for a bad one.
  Handlers parse their model on their first line.
- Unknown payload keys are rejected (`extra="forbid"`). Before turning this on, check the
  keys already stored in `jobs.payload` in each environment (read-only):
  `SELECT job_type, key, count(*) FROM jobs, json_object_keys(payload::json) AS key GROUP BY 1, 2 ORDER BY 1, 2;`
- Pydantic's default lax mode: `"5"` is accepted as `5`.
- An unknown job type at enqueue answers 400. Today `POST /jobs` queues it and the worker
  finds no handler.
- Typed results are deferred to their own step.

`tests/test_job_payloads.py` pins how each handler reads its payload today: the TWS
connection defaults and overrides for all 13 TWS handlers, each handler's field defaults
and the values it passes on, the payloads it rejects, and the FlexQuery window, child
payloads, and check counter. The tests check what reaches the service and whether a
payload is rejected, not the error text, so they should pass unchanged after the change.

**Step 1 done (2026-11-29).** `src/services/job_payloads.py` has a model for every job
type, and `PAYLOAD_MODELS` in `src/services/jobs.py` maps each type to its model.
`enqueue_job` validates every payload and raises `ServiceError`, so `POST /jobs` answers 400
for a bad payload or an unknown job type. The 13 TWS handlers parse their model, and
`TwsPayload.connection()` replaced `TwsConnection.from_payload`. The #403 tests passed
unchanged. Four older tests changed on purpose: `contracts.sync` now rejects `specs` entries
that are not objects instead of skipping them, and two tests no longer match the old error
type and text. Two test fixtures that queued invalid payloads now send valid ones.

The positions API sends `account_code` to `intraday.sync.tws` and `option_metrics.sync.tws`,
which ignore it. Their model accepts it so the two buttons keep working.

**Step 2 done (2026-11-29).** The 6 FlexQuery handlers parse their models and build the
payloads of the jobs they queue from them. The window rule moved from `_flexquery_window`
to `FlexWindow.window()`, and the check counter is written back through the model. Nothing
in `src/workers/jobs.py` reads `payload.get` any more. The #403 tests passed unchanged.

Still open: typed results (`TypedDict` per handler), deferred until wanted.

- `src/workers/jobs.py`: handlers do `payload = job.payload or {}` and then
  `payload.get(...)` (53 calls). 25 handlers return a bare `-> dict`. There are 118
  `dict[str, Any]` across `src/`.
- Fix: add one Pydantic model per job type. Validate it at enqueue
  (`src/services/jobs.py`) and parse it at the start of each handler. Give each handler
  a typed result model, or a `TypedDict` where the result is stored as JSON.
- Do this after item 4, so the payload models can hold a `TwsConnection`.

## Medium

### 4. Repeated TWS connect code, and `TwsConnection`

**Done (2026-11-29).** Added `src/services/tws_connection.py` with a frozen
`TwsConnection` (`from_payload` keeps the old payload, env, and default rules), `open_ib`,
and a `connect_ib` context manager. They are now the only place that calls `ib.connect`
outside the async order stream and the standalone scripts. `IBSessionPool.get(conn)` and
all 14 TWS handlers use them, and `resolve_tws_connection` and `_resolve_quotes_connection`
are gone. Deleted the seven unused self-connecting wrappers (`sync_contracts`,
`sync_activated_products`, `sync_trades_once`, `sync_orders_once`, `sync_positions_once`,
`fetch_and_add_instrument`, `refresh_watch_list_quotes`) and `market_data`'s `_connect`
and `_fetch_tickers_connected`. `fetch_futures_prices`, `fetch_snapshot`,
`fetch_futures_options`, and `sync_futures_chain` now take a required `ib` and no
connection fields. `scripts/download_positions.py` uses `connect_ib`. This removed four
`noqa: PLR0913`, fewer than the eight estimated below.

- `ib.connect(host, port, clientId=..., timeout=...)` appears 10 times across 8
  modules: `contract_sync`, `market_data`, `order_sync_tws`, `position_sync_tws`,
  `trade_sync_tws`, `watchlist_instrument_sync`, `watchlist_quotes`, and
  `workers/jobs.py`.
- `resolve_tws_connection` in `src/workers/jobs.py:115` returns a bare 4-tuple.
- Fix (directional):

  ```python
  @dataclass(frozen=True)
  class TwsConnection:
      host: str
      port: int
      client_id: int
      connect_timeout_seconds: float = 20.0

      @classmethod
      def from_payload(cls, payload: dict, *, default_client_id: int) -> "TwsConnection": ...
  ```

  Add a `connect_ib(conn)` context manager. Services take `conn: TwsConnection` (or an
  `IB` from the existing `IBSessionPool` in `src/workers/jobs.py:64`), not four
  separate parameters.

- This also removes about 8 of the 26 `noqa: PLR0913` (item 11).

### 5. Imports inside functions without a reason (about 40)

**Done (2026-11-28).** Moved all 36 imports in `src/workers/jobs.py` and 11 in
`src/api/routers/futures.py` to the top of the file, along with one each in
`market_data.py`, `contract_sync.py`, and `watch_lists.py`. None hit an import cycle.
Ruff `PLC0415` is on. `tests/`, `scripts/`, and `tradebot_agent.py` are exempt in
`pyproject.toml` (see item 12 for the tradebot exemption). Three tests that patched a
handler's service function on its source module now patch it on `src.workers.jobs`.

- `src/workers/jobs.py:147-773` imports inside nearly every handler, including names
  that are already imported at the top (`src.services.jobs`).
- `src/api/routers/futures.py` imports `timedelta`, `func`, `aliased`, `math`,
  `OptionChainMeta`, `LatestFutures`, and `option_filters` inside functions, and imports
  `math` twice (lines 421 and 425).
- These imports do not avoid a cycle: nothing in `src/services`, `src/api`, or
  `src/models.py` imports `src.workers`.
- Fix: move all of them to the top of the file, and merge them into the existing
  `src.services.jobs` import block. If one move raises an import error, that is a real
  cycle. Break the dependency, or keep only that one import inside the function with a
  one-line comment that says why.
- Guard: enable Ruff `PLC0415` so new imports inside functions fail lint.
- Verify: `uv run python scripts/check.py src.workers.jobs` and Ruff.

### 6. Routers hold domain logic

**`futures.py` part done (2026-11-28).** All five routes take
`db: Session = DB_SESSION_DEPENDENCY` like the other routers, so `futures.py` no longer
opens its own sessions. `tests/test_futures_api.py` now covers term-structure and
options through the test session.

**All three planned moves done (2026-11-29).** Moved code as is, with no API change:

- The trade lifecycle, realized-P&L, and display rules went from `trades.py` to
  `src/services/trade_lifecycle.py`. The tests no longer import private names from the
  router.
- The `GET /trade-groups` query builders (`filtered_group_query` and the filters it uses,
  plus `primary_strategy_subquery`) went from `trade_groups.py` to
  `src/services/trade_group_queries.py`.
- The assignment writes (assign, unassign, and reassign for settled fills, positions, and
  live fills, plus group delete) went from `trade_groups.py` to
  `src/services/trade_group_assignments.py`. The routes keep the HTTP layer, commit, and
  publish the SSE events. A fill already in another group raises `AlreadyAssignedError`
  (409). `trade_groups.py` is now 1,091 lines.

**Tests for move 3 added (2026-11-29).** `tests/test_trade_group_assignments_api.py`
pins down the current behavior of the 7 assignment routes, group delete, and the timeline.
It checks link rows, audit events, error status and `detail`, and the SSE events each route
publishes.

Those tests passed unchanged after the move. The other read paths stay in the routers until
a feature next touches them.

- `src/api/routers/trade_groups.py` (1,513 lines, 31 queries, 9 commits) and
  `src/api/routers/trades.py` (953 lines, 24 queries).
- `src/api/routers/futures.py` opens `Session(get_engine())` 5 times. All other
  routers use `Depends(get_db)`.
- Fix: switch `futures.py` to `Depends(get_db)` now (small). Move query and mutation
  logic from the large routers into `src/services/` when a feature next touches them.
  Do not do a big-bang move.

### 7. Date math that depends on the server time zone

**Done (2026-11-28).** Added `exchange_today()` to `src/utils/time.py`. It returns today's
date in America/Chicago, the same reference trade date `intraday_overlay.py` uses.
Every `date.today()` and naive `datetime.now()` in `src/` now calls it: the five listed
files, plus `option_expiry.py`, `contract_sync.py`, and `cl_contracts.py`, which did the
same DTE and expiry math. `tests/test_time.py` pins the clock on both sides of Chicago
midnight, in winter and summer, and checks DTE and `previous_business_day`.

- `date.today()` / `datetime.now()` are used for DTE and expiry math in
  `src/api/routers/futures.py`, `src/api/routers/structures.py:43`,
  `src/services/market_data.py:341`, `src/services/execution_display.py:48`, and
  `src/services/trade_sync_flexquery.py:48`.
- Risk: DTE filters are off by one day near midnight.
- Fix: one helper that gives "today" in an explicit time zone (exchange time, or UTC
  where that is the intent). Replace the calls. Add tests that pin the clock near
  midnight.

## Low

### 8. Re-export `__init__.py` files

**Done (2026-11-28).** Both files are now empty; `semantic/__init__.py` keeps its package
docstring. No caller used the re-exports: `main.py` imports each router as a submodule,
and the semantic callers import from `loader`, `resolver`, and `executor` directly.

- `src/api/routers/__init__.py` and `src/services/semantic/__init__.py` re-export with
  `__all__`, so each symbol has two import paths.
- Fix: import from the canonical module and empty the `__init__.py` files.

### 9. `global` cache in crypto

**Done (2026-11-28).** `_get_fernet` is `@cache`d, and `reset_cache()` calls
`_get_fernet.cache_clear()`. A failed key load still raises without caching. A new
test in `tests/test_crypto.py` checks that the key set stays cached until a reset.

- `src/utils/crypto.py:52,71` uses `global _cached_fernet`.
- Fix: `@cache` on `_get_fernet`, and `reset_cache()` calls `_get_fernet.cache_clear()`.
  This matches `src/db.py:19`.

### 10. Side effects at import time

**Done (2026-11-28), except `tradebot_agent.py`.** `src/api/main.py` loads `.env.<ENV>`
at the start of the app's lifespan, not at import. `API_BASE_URL` is read when a
request is sent, through `api_base_url()` in `src/services/api_notify.py`, which
`worker_heartbeat.py` now shares. `src/db.py` reads its settings through `env_vars`.
`tradebot_agent.py` is unchanged because the tradebot is out of scope (see item 12).

- `src/api/main.py:40-41` reads `ENV` and runs `load_dotenv` at import.
- `src/services/tradebot_agent.py:87` and `src/services/worker_heartbeat.py:27` read
  environment variables into module constants.
- `src/db.py` reads `os.environ` directly instead of `src/utils/env_vars.py`.
- Fix: read config in a function or at app startup, and route through `env_vars`.

### 11. Ruff suppressions instead of refactors

- 26 `noqa: PLR0913` and 10 `noqa: C901`, most added in #353. Three groups:
  1. **TWS connection fields (about 8).** Done (2026-11-29) with item 4: four removed.
     The rest carried filter fields, not connection fields.
  2. **Filter/spec bundles (about 10).** `contract_lookup.find_contracts` /
     `select_contract`, `contract_sync._upsert_contract` (`spec_*` fields), and
     `futures._build_options_query`. Group each set into a frozen dataclass
     (`ContractFilter`, `ContractSpec`).
  3. **FastAPI routes (about 6).** Many parameters are normal for a route. Keep the
     suppression, or add a per-file ignore for `src/api/routers/*`. Use a Pydantic query
     model (`Annotated[Model, Query()]`) only where a filter set is reused.
- Look at the `C901` functions when you next edit each one. No dedicated pass.

### 12. Tradebot returns error strings

**Out of scope (2026-11-28).** The tradebot is not a focus. Leave this item as it is.

- `src/api/routers/tradebot.py:61`: any exception becomes HTTP 200 with
  `"Tradebot error: <raw exception>"` as the chat reply. Nothing is logged, and SQL or
  driver text can leak to the UI. `except ValueError` is too broad for the 400 case.
  - Fix: add a `TradebotConfigError` and map it to `HTTPException(400)`. Remove the
    broad catch, so FastAPI's 500 handler logs the error and hides the details.
- `src/services/tradebot_agent.py:1240`: catching here is correct, because a tool
  failure must not end the chat loop. But the raw `str(exc)` goes to the LLM, and
  nothing is logged.
  - Fix: add a `ToolError` whose message is safe to show. Return its text. For any
    other exception, call `logger.exception` and return a generic
    `"Tool '<name>' failed with an internal error."`.
  - Keep the `_ToolArgsError` path at line 1236 as is.

## Order of work

1. Item 1 (swallowed order-sync errors). Done.
2. Item 5 (imports). Done. Item 12 (tradebot errors) is out of scope.
3. Item 4 (`TwsConnection` + `connect_ib`), which clears part of item 11. Done.
4. Item 3 (typed job payloads), built on item 4.
5. Item 7 (date helper). Done.
6. Items 8, 9, 10, the `futures.py` part of item 6 (all done), and item 11 group 2, as small PRs.
7. Item 2 and the rest of item 6: do them as you touch the code. Line up item 2 with the
   ib_async v3 upgrade.

## Verification (per PR)

`uv run python scripts/check.py`, Ruff, Pyright, and `task test`. For items 1, 7, and
12, add tests that cover the new behavior: the logged fallback, a clock near midnight,
and the tool or route error shape.
