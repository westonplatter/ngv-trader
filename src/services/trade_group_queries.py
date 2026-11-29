"""SQL for listing trade groups: the primary-strategy column and the list filters.

``filtered_group_query`` builds the ``GET /trade-groups`` select; the other
builders are the correlated expressions it composes.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import and_, func, literal, or_, select

from src.models import Strategy, TradeExecution, TradeGroup, TradeGroupExecution, TradeGroupLiveExecution
from src.services.strategies import normalize_strategy_name
from src.services.trade_group_instruments import instrument_filter_condition
from src.utils.sql import escape_like


def primary_strategy_subquery():
    """Correlated subquery to get the strategy name for a trade group."""
    return select(Strategy.name).where(Strategy.id == TradeGroup.strategy_id).correlate(TradeGroup).scalar_subquery().label("primary_strategy_value")


def group_account_exposure(account_id: int):
    """Correlated: the group is owned by this account, or holds a fill in it.

    ``trade_groups.account_id`` is only the account of the group's *first*
    assigned fill, and V1 assignment is deliberately cross-account — so a group
    routinely holds legs in an account it is not "owned" by. Selecting on
    ownership alone hid those groups from that account's view even though the
    detail panel reports real capital and P&L for them there.

    The ownership arm is kept so a group with no fills yet still appears
    somewhere; the live arm covers a group whose only exposure in an account is
    a preemptively-tagged unsettled fill.
    """
    settled_leg = (
        select(literal(1))
        .select_from(TradeGroupExecution)
        .join(TradeExecution, TradeExecution.id == TradeGroupExecution.trade_execution_id)
        .where(
            TradeGroupExecution.trade_group_id == TradeGroup.id,
            TradeExecution.account_id == account_id,
        )
        .correlate(TradeGroup)
        .exists()
    )
    live_leg = (
        select(literal(1))
        .select_from(TradeGroupLiveExecution)
        .where(
            TradeGroupLiveExecution.trade_group_id == TradeGroup.id,
            TradeGroupLiveExecution.account_id == account_id,
        )
        .correlate(TradeGroup)
        .exists()
    )
    return or_(TradeGroup.account_id == account_id, settled_leg, live_leg)


def group_strategy_is(name: str):
    """Correlated EXISTS: the group's strategy has this name."""
    return (
        select(Strategy.id)
        .where(
            and_(
                Strategy.id == TradeGroup.strategy_id,
                Strategy.normalized_name == normalize_strategy_name(name),
            )
        )
        .correlate(TradeGroup)
        .exists()
    )


def group_text_search(q: str):
    """Free-text match across the group name and its strategy name."""
    escaped_q = escape_like(normalize_strategy_name(q))
    strategy_name_exists = (
        select(Strategy.id)
        .where(
            and_(
                Strategy.id == TradeGroup.strategy_id,
                Strategy.normalized_name.like(f"%{escaped_q}%", escape="\\"),
            )
        )
        .correlate(TradeGroup)
        .exists()
    )
    return or_(func.lower(TradeGroup.name).like(f"%{escaped_q}%", escape="\\"), strategy_name_exists)


def filtered_group_query(  # noqa: PLR0913
    *,
    account_id: int | None,
    status_filter: str | None,
    strategy: str | None,
    q: str | None,
    instrument: str | None,
    opened_from: datetime | None,
    opened_to: datetime | None,
):
    """The trade-group select with every list filter applied.

    Every filter is a WHERE on the same statement, so they compose and — this is
    the part that matters for the instrument pattern — all of them narrow the set
    before the caller's ``LIMIT`` is applied.

    Raises ``InstrumentPatternError`` on a malformed instrument pattern; the
    caller maps that to a 400.
    """
    stmt = select(TradeGroup, primary_strategy_subquery())
    if account_id is not None:
        stmt = stmt.where(group_account_exposure(account_id))
    if status_filter is not None:
        stmt = stmt.where(TradeGroup.status == status_filter)
    if opened_from is not None:
        stmt = stmt.where(TradeGroup.opened_at >= opened_from)
    if opened_to is not None:
        stmt = stmt.where(TradeGroup.opened_at <= opened_to)
    if strategy:
        stmt = stmt.where(group_strategy_is(strategy))
    if q:
        stmt = stmt.where(group_text_search(q))
    if instrument:
        stmt = stmt.where(instrument_filter_condition(instrument))
    return stmt
