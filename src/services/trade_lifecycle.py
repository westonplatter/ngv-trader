"""Trade and fill lifecycle (Open / Close / Roll), realized P&L, and display rules.

Pure rules shared by the trades API. They take model rows or raw execution
payloads and return display values; they do no HTTP and run no queries
(``execution_display_priority`` returns a SQL expression for callers to sort by).
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence

from sqlalchemy import case

from src.models import LiveExecution, Trade, TradeExecution
from src.services.execution_display import contract_display_from_raw
from src.services.execution_pnl import ExecutionPnlRow, realized_pnl_total
from src.utils.contract_display import contract_display_name

EXEC_ROLE_DISPLAY_PRIORITY = {
    "combo_summary": 0,
    "standalone": 1,
    "leg": 2,
}
_OPEN_CLOSE_DISPLAY = {
    "O": "Open",
    "OPEN": "Open",
    "OPENING": "Open",
    "TOOPEN": "Open",
    "OPENPOSITION": "Open",
    "C": "Close",
    "CLOSE": "Close",
    "CLOSING": "Close",
    "TOCLOSE": "Close",
    "CLOSEPOSITION": "Close",
}


def trade_contract_display_name(trade: Trade, execution_raw: dict | None) -> str | None:
    from_execution = contract_display_from_raw(execution_raw, None)
    if from_execution:
        return from_execution

    if not trade.symbol and not trade.sec_type:
        return None

    return contract_display_name(
        symbol=trade.symbol,
        sec_type=trade.sec_type,
        exchange=trade.exchange,
        include_exchange=False,
    )


def execution_display_priority():
    return case(
        *[(TradeExecution.exec_role == role, priority) for role, priority in EXEC_ROLE_DISPLAY_PRIORITY.items()],
        else_=99,
    )


def combo_lifecycle(leg_lifecycles: Iterable[str | None]) -> str | None:
    """Open/Close/Roll for a combo's BAG summary, derived from its legs.

    The BAG row carries no open/close indicator of its own. A combo whose legs
    all open (e.g. a new vertical spread) is an Open, all closing is a Close,
    and a mix — close one leg, open another — is a Roll. ``None`` when no leg
    reports an indicator.
    """
    known = {lifecycle for lifecycle in leg_lifecycles if lifecycle is not None}
    if known == {"Open"}:
        return "Open"
    if known == {"Close"}:
        return "Close"
    if known == {"Open", "Close"}:
        return "Roll"
    return None


def trade_lifecycle_from_execution(
    raw: dict | None,
    exec_role: str | None,
    trade_executions: Sequence[ExecutionPnlRow] = (),
) -> str | None:
    """Open/Close for a fill; for a combo summary, the rollup of its legs.

    ``trade_executions`` is the trade's ``(raw, exec_role, is_canonical)`` rows,
    needed only to classify a ``combo_summary``.
    """
    if exec_role == "combo_summary":
        return combo_lifecycle(
            trade_lifecycle_from_execution(leg_raw, leg_role) for leg_raw, leg_role, is_canonical in trade_executions if leg_role == "leg" and is_canonical
        )

    if not raw:
        return None

    # FlexQuery: flat top-level field
    for field in ("openCloseIndicator", "openClose", "positionEffect"):
        value = raw.get(field)
        normalized = _OPEN_CLOSE_DISPLAY.get(str(value or "").strip().upper())
        if normalized is not None:
            return normalized

    # TWS: fields nested under raw.execution
    execution = raw.get("execution")
    if isinstance(execution, dict):
        for field in ("openClose", "positionEffect"):
            value = execution.get(field)
            normalized = _OPEN_CLOSE_DISPLAY.get(str(value or "").strip().upper())
            if normalized is not None:
                return normalized

    return None


def trade_realized_pnl_from_executions(executions: Sequence[ExecutionPnlRow]) -> float | None:
    """A trade's realized PnL: the shared combo-aware rule over its canonical fills.

    A trade carries every revision of a fill; only the canonical one counts.
    """
    return realized_pnl_total(row for row in executions if row.is_canonical)


def lifecycle_from_live_execution(le: LiveExecution, combo_lifecycle: str | None = None) -> str | None:
    """Open/Close for an unsettled live fill, derived from realized P&L.

    The real-time ``ib_async.Execution`` carries no ``openClose`` or
    ``positionEffect`` — the indicator settled rows show comes from FlexQuery's
    ``Open/CloseIndicator``, a post-trade FIFO netting determination IBKR does
    not stamp on the fill. So it has to be derived here rather than read, and
    ``trade_lifecycle_from_execution`` (raw-based) cannot be reused.

    IBKR reports a non-zero ``realizedPNL`` only when a fill *reduces* a
    position, which makes it a serviceable proxy for Close. Best-effort by
    design: an exact-breakeven scratch close misclassifies as Open, and
    FlexQuery's authoritative indicator supersedes this at settlement.

    The Expired action is unreachable from this feed — an option expiration
    produces no fill — so unsettled rows never show it.

    A combo summary has no fill-level P&L of its own; it takes
    ``combo_lifecycle``, the rollup of its legs (see the ``combo_lifecycle()`` function).
    """
    if le.exec_role == "combo_summary":
        return combo_lifecycle
    if le.realized_pnl is not None and le.realized_pnl != 0:
        return "Close"
    return "Open"
