"""Which fills belong to a trade group: assign, unassign, reassign, and delete.

Settled fills (``TradeExecution``) link through ``TradeGroupExecution`` and every
change writes a ``TradeGroupExecutionEvent`` audit row. Live, not-yet-settled
fills (``LiveExecution``) link through ``TradeGroupLiveExecution`` by
``ib_exec_id``, with no audit rows. A combo is tagged as a unit.

Functions write to the session without committing; the router commits and
publishes the SSE events. Bad input raises a ``ServiceError``.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from datetime import datetime, timezone

from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from src.models import (
    LiveExecution,
    TradeExecution,
    TradeGroup,
    TradeGroupExecution,
    TradeGroupExecutionEvent,
    TradeGroupLink,
    TradeGroupLiveExecution,
)
from src.services.errors import NotFoundError, ServiceError

ASSIGNMENT_SOURCES = {"manual", "rule", "agent"}


class AlreadyAssignedError(ServiceError):
    """A settled fill already belongs to another group and the caller did not force the move. The API answers 409."""

    status_code = 409


def _require_source(source: str) -> None:
    if source not in ASSIGNMENT_SOURCES:
        raise ServiceError("Invalid source")


def _ensure_group(db: Session, trade_group_id: int) -> TradeGroup:
    group = db.get(TradeGroup, trade_group_id)
    if group is None:
        raise NotFoundError("Trade group not found")
    return group


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


def delete_trade_group(
    db: Session,
    trade_group_id: int,
    *,
    source: str,
    created_by: str,
    reason: str | None,
) -> None:
    """Delete a group: unassign its settled fills (with audit rows), drop its group links, then the group."""
    _require_source(source)

    _ensure_group(db, trade_group_id)
    assignments = db.execute(select(TradeGroupExecution).where(TradeGroupExecution.trade_group_id == trade_group_id)).scalars().all()

    for assignment in assignments:
        db.add(
            TradeGroupExecutionEvent(
                trade_execution_id=assignment.trade_execution_id,
                from_trade_group_id=trade_group_id,
                to_trade_group_id=None,
                event_type="unassigned",
                source=source,
                created_by=created_by,
                reason=reason,
                event_at=_now_utc(),
            )
        )
        db.delete(assignment)

    db.query(TradeGroupLink).filter(
        or_(
            TradeGroupLink.parent_trade_group_id == trade_group_id,
            TradeGroupLink.child_trade_group_id == trade_group_id,
        )
    ).delete()
    db.query(TradeGroup).filter(TradeGroup.id == trade_group_id).delete()


def assign_executions(  # noqa: PLR0913
    db: Session,
    trade_group_id: int,
    execution_ids: Sequence[int],
    *,
    source: str,
    created_by: str,
    confidence: float | None,
    reason: str | None,
    force_reassign: bool,
) -> None:
    """Assign settled fills to a group. A fill already in another group raises ``AlreadyAssignedError`` unless ``force_reassign``."""
    # Intentional: trade-group membership is cross-account in V1.
    # Do not require TradeGroup.account_id to match TradeExecution.account_id.
    _require_source(source)

    trade_group = _ensure_group(db, trade_group_id)
    executions = db.execute(select(TradeExecution).where(TradeExecution.id.in_(execution_ids))).scalars().all()
    if len(executions) != len(set(execution_ids)):
        raise NotFoundError("One or more executions not found")

    # Auto-populate account_id from the first assigned execution when not yet set.
    if trade_group.account_id is None and executions:
        trade_group.account_id = executions[0].account_id
        trade_group.updated_at = _now_utc()

    for execution in executions:
        existing = db.execute(select(TradeGroupExecution).where(TradeGroupExecution.trade_execution_id == execution.id)).scalar_one_or_none()
        if existing and existing.trade_group_id == trade_group_id:
            continue
        if existing and not force_reassign:
            raise AlreadyAssignedError(f"Execution {execution.id} already assigned")

        if existing:
            previous_group_id = existing.trade_group_id
            existing.trade_group_id = trade_group_id
            existing.source = source
            existing.created_by = created_by
            existing.confidence = confidence
            existing.assigned_at = _now_utc()
            event_type = "reassigned"
        else:
            db.add(
                TradeGroupExecution(
                    trade_group_id=trade_group_id,
                    trade_execution_id=execution.id,
                    source=source,
                    created_by=created_by,
                    confidence=confidence,
                    assigned_at=_now_utc(),
                )
            )
            previous_group_id = None
            event_type = "assigned"

        db.add(
            TradeGroupExecutionEvent(
                trade_execution_id=execution.id,
                from_trade_group_id=previous_group_id,
                to_trade_group_id=trade_group_id,
                event_type=event_type,
                source=source,
                created_by=created_by,
                confidence=confidence,
                reason=reason,
                event_at=_now_utc(),
            )
        )


def unassign_executions(
    db: Session,
    trade_group_id: int,
    execution_ids: Sequence[int],
    *,
    source: str,
    created_by: str,
    reason: str | None,
) -> None:
    """Remove settled fills from a group. Fills not in the group are ignored."""
    _require_source(source)

    _ensure_group(db, trade_group_id)
    assignments = (
        db.execute(
            select(TradeGroupExecution).where(
                and_(
                    TradeGroupExecution.trade_group_id == trade_group_id,
                    TradeGroupExecution.trade_execution_id.in_(execution_ids),
                )
            )
        )
        .scalars()
        .all()
    )

    for assignment in assignments:
        db.add(
            TradeGroupExecutionEvent(
                trade_execution_id=assignment.trade_execution_id,
                from_trade_group_id=trade_group_id,
                to_trade_group_id=None,
                event_type="unassigned",
                source=source,
                created_by=created_by,
                reason=reason,
                event_at=_now_utc(),
            )
        )
        db.delete(assignment)


def _upsert_settled_execution_link(  # noqa: PLR0913
    db: Session,
    *,
    trade_execution_id: int,
    trade_group_id: int,
    source: str,
    created_by: str,
    confidence: float | None,
    reason: str | None,
) -> None:
    """Assign (or move) a settled execution to a group, idempotently.

    Mirrors ``assign_executions`` but never raises on an existing assignment —
    a fan-out from a position should just move the fill to the target group.
    """
    existing = db.execute(select(TradeGroupExecution).where(TradeGroupExecution.trade_execution_id == trade_execution_id)).scalar_one_or_none()
    if existing is not None and existing.trade_group_id == trade_group_id:
        return
    if existing is not None:
        previous_group_id = existing.trade_group_id
        existing.trade_group_id = trade_group_id
        existing.source = source
        existing.created_by = created_by
        existing.confidence = confidence
        existing.assigned_at = _now_utc()
        event_type = "reassigned"
    else:
        db.add(
            TradeGroupExecution(
                trade_group_id=trade_group_id,
                trade_execution_id=trade_execution_id,
                source=source,
                created_by=created_by,
                confidence=confidence,
                assigned_at=_now_utc(),
            )
        )
        previous_group_id = None
        event_type = "assigned"
    db.add(
        TradeGroupExecutionEvent(
            trade_execution_id=trade_execution_id,
            from_trade_group_id=previous_group_id,
            to_trade_group_id=trade_group_id,
            event_type=event_type,
            source=source,
            created_by=created_by,
            confidence=confidence,
            reason=reason,
            event_at=_now_utc(),
        )
    )


def assign_positions(  # noqa: PLR0913
    db: Session,
    trade_group_id: int,
    positions: Sequence[tuple[int, int]],
    *,
    source: str,
    created_by: str,
    confidence: float | None,
    reason: str | None,
) -> None:
    """Assign whole positions, given as ``(account_id, con_id)`` pairs, to a group.

    A position is just a rollup of fills, so this fans out to the position's
    constituent *executions* — uniform with FlexQuery — rather than tagging the
    net instrument. Two execution layers are covered:
      - settled fills (``TradeExecution``) -> ``TradeGroupExecution``;
      - live, not-yet-settled fills (``LiveExecution``) -> ``TradeGroupLiveExecution``,
        keyed by ib_exec_id so a real-time TWS position can be grouped immediately.
    For partial (per-fill) assignment, use the per-execution tagging flow.
    """
    _require_source(source)

    trade_group = _ensure_group(db, trade_group_id)

    # Auto-populate account_id from the first assigned position when not yet set.
    if trade_group.account_id is None and positions:
        trade_group.account_id = positions[0][0]
        trade_group.updated_at = _now_utc()

    for account_id, con_id in positions:
        settled = (
            db.execute(
                select(TradeExecution.id).where(
                    and_(
                        TradeExecution.account_id == account_id,
                        TradeExecution.con_id == con_id,
                    )
                )
            )
            .scalars()
            .all()
        )
        for execution_id in settled:
            _upsert_settled_execution_link(
                db,
                trade_execution_id=execution_id,
                trade_group_id=trade_group_id,
                source=source,
                created_by=created_by,
                confidence=confidence,
                reason=reason,
            )

        live = (
            db.execute(
                select(LiveExecution).where(
                    and_(
                        LiveExecution.account_id == account_id,
                        LiveExecution.con_id == con_id,
                    )
                )
            )
            .scalars()
            .all()
        )
        for live_exec in live:
            existing = db.execute(select(TradeGroupLiveExecution).where(TradeGroupLiveExecution.ib_exec_id == live_exec.ib_exec_id)).scalar_one_or_none()
            if existing is not None:
                existing.trade_group_id = trade_group_id
                existing.account_id = live_exec.account_id
                existing.con_id = live_exec.con_id
                existing.source = source
                existing.created_by = created_by
                existing.confidence = confidence
                existing.assigned_at = _now_utc()
            else:
                db.add(
                    TradeGroupLiveExecution(
                        trade_group_id=trade_group_id,
                        ib_exec_id=live_exec.ib_exec_id,
                        account_id=live_exec.account_id,
                        con_id=live_exec.con_id,
                        source=source,
                        created_by=created_by,
                        confidence=confidence,
                        assigned_at=_now_utc(),
                    )
                )


def unassign_positions(
    db: Session,
    trade_group_id: int,
    positions: Sequence[tuple[int, int]],
    *,
    source: str,
    created_by: str,
    reason: str | None,
) -> None:
    """Remove whole positions, given as ``(account_id, con_id)`` pairs, from a group by unassigning all their fills."""
    _require_source(source)

    _ensure_group(db, trade_group_id)
    for account_id, con_id in positions:
        settled_links = (
            db.execute(
                select(TradeGroupExecution)
                .join(
                    TradeExecution,
                    TradeExecution.id == TradeGroupExecution.trade_execution_id,
                )
                .where(
                    and_(
                        TradeGroupExecution.trade_group_id == trade_group_id,
                        TradeExecution.account_id == account_id,
                        TradeExecution.con_id == con_id,
                    )
                )
            )
            .scalars()
            .all()
        )
        for link in settled_links:
            db.add(
                TradeGroupExecutionEvent(
                    trade_execution_id=link.trade_execution_id,
                    from_trade_group_id=trade_group_id,
                    to_trade_group_id=None,
                    event_type="unassigned",
                    source=source,
                    created_by=created_by,
                    reason=reason,
                    event_at=_now_utc(),
                )
            )
            db.delete(link)

        live_links = (
            db.execute(
                select(TradeGroupLiveExecution).where(
                    and_(
                        TradeGroupLiveExecution.trade_group_id == trade_group_id,
                        TradeGroupLiveExecution.account_id == account_id,
                        TradeGroupLiveExecution.con_id == con_id,
                    )
                )
            )
            .scalars()
            .all()
        )
        for link in live_links:
            db.delete(link)


def _live_combo_siblings(db: Session, live_execs: Iterable[LiveExecution]) -> dict[str, LiveExecution]:
    """Every other live fill belonging to the same combo order(s).

    A combo is tagged as a unit: naming any one of its fills pulls in the BAG
    summary and all legs. This matters beyond tidiness — position attribution is
    keyed by ``con_id``, and the BAG summary carries a placeholder conId that
    matches no position, so tagging the summary alone would attribute nothing.

    Returns ``{ib_exec_id: LiveExecution}`` for the siblings only (the inputs are
    not re-included). Empty when none of the inputs belong to a combo.
    """
    perm_ids = {le.ib_perm_id for le in live_execs if le.exec_role in {"combo_summary", "leg"} and le.ib_perm_id}
    order_ids = {le.ib_order_id for le in live_execs if le.exec_role in {"combo_summary", "leg"} and not le.ib_perm_id and le.ib_order_id}
    if not perm_ids and not order_ids:
        return {}

    clauses = []
    if perm_ids:
        clauses.append(LiveExecution.ib_perm_id.in_(perm_ids))
    if order_ids:
        clauses.append(and_(LiveExecution.ib_perm_id.is_(None), LiveExecution.ib_order_id.in_(order_ids)))
    named = {le.ib_exec_id for le in live_execs}
    siblings = db.execute(select(LiveExecution).where(or_(*clauses))).scalars().all()
    return {le.ib_exec_id: le for le in siblings if le.ib_exec_id not in named}


def assign_live_executions(
    db: Session,
    trade_group_id: int,
    ib_exec_ids: Sequence[str],
    *,
    source: str,
    created_by: str,
    confidence: float | None,
) -> None:
    """Preemptively tag unsettled TWS fills (by ib_exec_id) to a group.

    Lets the desk assign a live fill to a trade group before it settles into
    ``trade_executions``. The link is keyed by ``ib_exec_id``; when FlexQuery (or
    the intraday purge) settles the fill, the carry-over folds it into the
    canonical ``TradeGroupExecution``. One group per live fill — assigning a fill
    already tagged elsewhere moves it here.
    """
    _require_source(source)

    trade_group = _ensure_group(db, trade_group_id)
    live_by_exec_id = {le.ib_exec_id: le for le in db.execute(select(LiveExecution).where(LiveExecution.ib_exec_id.in_(ib_exec_ids))).scalars().all()}
    missing = [eid for eid in ib_exec_ids if eid not in live_by_exec_id]
    if missing:
        raise NotFoundError(f"Unknown live execution(s): {', '.join(missing)}")
    live_by_exec_id.update(_live_combo_siblings(db, live_by_exec_id.values()))

    if trade_group.account_id is None and live_by_exec_id:
        trade_group.account_id = next(iter(live_by_exec_id.values())).account_id
        trade_group.updated_at = _now_utc()

    for ib_exec_id, live_exec in live_by_exec_id.items():
        existing = db.execute(select(TradeGroupLiveExecution).where(TradeGroupLiveExecution.ib_exec_id == ib_exec_id)).scalar_one_or_none()
        if existing is not None:
            existing.trade_group_id = trade_group_id
            existing.account_id = live_exec.account_id
            existing.con_id = live_exec.con_id
            existing.source = source
            existing.created_by = created_by
            existing.confidence = confidence
            existing.assigned_at = _now_utc()
        else:
            db.add(
                TradeGroupLiveExecution(
                    trade_group_id=trade_group_id,
                    ib_exec_id=ib_exec_id,
                    account_id=live_exec.account_id,
                    con_id=live_exec.con_id,
                    source=source,
                    created_by=created_by,
                    confidence=confidence,
                    assigned_at=_now_utc(),
                )
            )


def unassign_live_executions(db: Session, trade_group_id: int, ib_exec_ids: Sequence[str], *, source: str) -> None:
    """Remove preemptive live-fill tags (by ib_exec_id) from a group."""
    _require_source(source)

    _ensure_group(db, trade_group_id)
    # Unassign the whole combo when any of its fills is named, mirroring assign.
    named = db.execute(select(LiveExecution).where(LiveExecution.ib_exec_id.in_(ib_exec_ids))).scalars().all()
    exec_ids = set(ib_exec_ids) | set(_live_combo_siblings(db, named))
    links = (
        db.execute(
            select(TradeGroupLiveExecution).where(
                and_(
                    TradeGroupLiveExecution.trade_group_id == trade_group_id,
                    TradeGroupLiveExecution.ib_exec_id.in_(exec_ids),
                )
            )
        )
        .scalars()
        .all()
    )
    for link in links:
        db.delete(link)
