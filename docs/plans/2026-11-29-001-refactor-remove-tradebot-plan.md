---
title: Remove the Tradebot chat feature - Plan
type: refactor
date: 2026-11-29
---

# Remove the Tradebot chat feature - Plan

**Status:** DONE. PR 1 (contract lookup endpoint, #402) merged. PR 2 removes the tradebot.

**Why:** trade decisions move from the in-app chat agent to an external LLM (Claude
Code) driving the app over MCP or REST. The chat, its LangGraph agent, and its LLM
config go; every capability the operator still needs stays reachable over REST.

## Footprint

- Self-contained. Only `src/api/routers/tradebot.py` and tests import
  `src/services/tradebot_agent.py`. `langgraph` is used nowhere else.
- No chat tables. No migration. Existing `source='tradebot'` rows stay as history.
- `src/services/contract_lookup.py` is used only by the agent. It is kept and
  exposed over REST (PR 1), not deleted.

## Tool coverage after removal

| Agent tool | Replacement |
| --- | --- |
| `list_accounts`, `list_positions`, `list_orders`, `list_jobs` | `GET /accounts`, `/positions`, `/orders`, `/orders/{id}/events`, `/jobs` |
| `enqueue_*_job`, `check_watchlist_job` | `POST /jobs`, `POST /orders/sync`, positions sync routes, `GET /jobs/{id}` |
| watch-list tools | `/watch-lists` routes |
| `list_activated_products` | `GET /activated-products` |
| `query_metric`, `trade_group_pnl` | MCP server (`src/mcp/semantic_server.py`) |
| `lookup_contract` | `GET /contracts/lookup` (PR 1) |
| `preview_order` | Dropped |

## Decisions

- `preview_order`: dropped; no preview endpoint.
- New MCP tools (contract lookup, jobs, watch lists): deferred. Claude Code uses REST for now.
- The jobs and orders status tables stay, on a new `/jobs` page. No sync button there;
  Positions and Trades already have them.

## PR 1: `feat(api): add contract lookup endpoint`

- `GET /api/v1/contracts/lookup` in `src/api/routers/contracts.py`, backed by
  `find_contracts_with_fallback()`. Hit: `contracts`. Miss: `pending_job_id` + `message`.
- `contract_lookup.py`: job `source` becomes `contract-lookup`; the miss message drops
  the agent-specific wording.
- Tests: `tests/test_contracts_api.py`.

## PR 2: `refactor!: remove the tradebot chat feature`

Backend:

- Delete `src/services/tradebot_agent.py`, `src/api/routers/tradebot.py`,
  `tests/test_tradebot_tools.py`.
- `src/api/main.py`: drop the router import and `include_router`.
- `tests/test_contract_lookup.py`: drop the three tests that drive agent tools; the
  service-level tests stay, and PR 1 covers the endpoint.
- `pyproject.toml` / `uv.lock`: remove `langgraph`.
- `.env.example`: remove `TRADEBOT_LLM_*` and `OPENAI_API_KEY`.
- `src/models.py`: `Order.source` and `Job.source` ORM defaults change from
  `"tradebot"` to a neutral value (Python-side default only, no migration).
- Reword comments that name the agent: `order_mutations.py`, `semantic/__init__.py`,
  `intraday_overlay.py`, `trade_group_pnl.py`, `semantic_server.py`,
  `osi/ngv_semantic_model.yaml`.

Frontend:

- New `components/JobsPage.tsx` at `/jobs` rendering the unchanged `JobsTable` and
  `OrdersSideTable` (side by side on wide screens, stacked on narrow).
- `navItems.ts`: "Tradebot" becomes "Jobs" (`/jobs`).
- `App.tsx`: `/`, the catch-all, and the old `/tradebot` URL redirect to `/jobs`;
  the page-title lookup and the full-height layout special case follow.
- Delete `TradebotChat.tsx`; remove `ai` and `@ai-sdk/react`.
- `lib/api.ts`: `apiFetch` existed for the chat stream; remove it or update its comment.
- `WatchListsPage.tsx`: reword the empty state that points at the chat.

Docs:

- Delete `docs/design/tradebot-chatbot.md`; regenerate indexes.
- Update `getting-started.md`, `codebase-map.md`, `workers.md`,
  `contract-ref-setup.md`, `semantic-queries.md`, `secrets-using-1password.md`,
  `frontend/README.md`, and the `grouped-dependency-upgrades` uv reference.
- Leave `docs/plans/*` and `CHANGELOG.md` as history.

## Verification

- `scripts/check.py`, Ruff, Pyright, `task test`.
- `rg -i 'tradebot|langgraph'` outside history files returns nothing.
- Frontend: `bun run typecheck && bun run lint && bun test && bun run build`.
- Manual: the app lands on `/jobs`, `/tradebot` redirects there, watch lists still work.
