"""Trade-group assignment routes: current behavior, pinned before the code moves to a service.

Covers the seven assign/unassign/reassign routes, group delete, and the timeline that
reads the audit trail they write. Each test checks the link rows, the
``TradeGroupExecutionEvent`` audit rows, the error status and ``detail``, and the SSE
events the route publishes.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.api.deps import get_db
from src.api.main import app
from src.models import (
    Account,
    LiveExecution,
    TradeExecution,
    TradeGroup,
    TradeGroupExecution,
    TradeGroupExecutionEvent,
    TradeGroupLink,
    TradeGroupLiveExecution,
)
from src.services.ui_events import UIEvent, broadcaster
from tests.trade_group_factories import (
    ACCOUNT_LSC,
    CON_CL,
    CON_NG,
    make_account,
    make_exec_id,
    make_execution,
    make_group,
    make_live_execution,
)

BASE = "/api/v1/trade-groups"
WHO = {"source": "manual", "created_by": "desk"}
COMBO_PERM_ID = 8888888
MISSING_ID = 123456789  # no group or execution has this id


@pytest.fixture
def client(db_session: Session) -> Iterator[TestClient]:
    """A TestClient whose requests run inside the test's rolled-back session."""
    app.dependency_overrides[get_db] = lambda: db_session
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def published(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, str]]:
    """``(topic, event)`` for every SSE event a route publishes, in order."""
    events: list[tuple[str, str]] = []

    def record(event: UIEvent) -> None:
        events.append((event.topic, event.event))

    monkeypatch.setattr(broadcaster, "publish", record)
    return events


@dataclass
class Desk:
    main: Account
    lsc: Account
    target: TradeGroup  # no account yet, so assignment fills it in
    other: TradeGroup
    cl_buy: TradeExecution  # unassigned
    cl_sell: TradeExecution  # unassigned
    cl_in_other: TradeExecution  # already in ``other``
    ng_fill: TradeExecution  # unassigned, a different position


@pytest.fixture
def desk(db_session: Session) -> Desk:
    main = make_account(db_session)
    lsc = make_account(db_session, ACCOUNT_LSC, "lsc")
    target = make_group(db_session, "Crude roll")
    other = make_group(db_session, "Crude hedge", main.id)
    return Desk(
        main=main,
        lsc=lsc,
        target=target,
        other=other,
        cl_buy=make_execution(db_session, group=None, account=main, con_id=CON_CL, exec_id=make_exec_id(41000001), side="BUY"),
        cl_sell=make_execution(db_session, group=None, account=main, con_id=CON_CL, exec_id=make_exec_id(41000002), side="SELL", quantity=-1.0),
        cl_in_other=make_execution(db_session, group=other, account=main, con_id=CON_CL, exec_id=make_exec_id(41000003)),
        ng_fill=make_execution(db_session, group=None, account=main, con_id=CON_NG, exec_id=make_exec_id(41000004), raw_symbol="NG"),
    )


def _settled_links(session: Session) -> dict[int, int]:
    """``{trade_execution_id: trade_group_id}`` for every settled link."""
    session.expire_all()
    return {row.trade_execution_id: row.trade_group_id for row in session.execute(select(TradeGroupExecution)).scalars()}


def _live_links(session: Session) -> dict[str, TradeGroupLiveExecution]:
    session.expire_all()
    return {row.ib_exec_id: row for row in session.execute(select(TradeGroupLiveExecution)).scalars()}


def _events(session: Session) -> list[tuple[int, int | None, int | None, str]]:
    """``(execution, from_group, to_group, event_type)`` for each audit row, oldest first."""
    session.expire_all()
    rows = session.execute(select(TradeGroupExecutionEvent).order_by(TradeGroupExecutionEvent.id)).scalars()
    return [(row.trade_execution_id, row.from_trade_group_id, row.to_trade_group_id, row.event_type) for row in rows]


def _group_account(session: Session, group_id: int) -> int | None:
    group = session.get(TradeGroup, group_id)
    assert group is not None
    return group.account_id


def _combo(session: Session, account: Account, first_seq: int) -> list[LiveExecution]:
    """A live two-leg combo: the BAG summary and two legs, sharing one perm id."""
    fills = []
    for offset, role in enumerate(("combo_summary", "leg", "leg")):
        fill = make_live_execution(session, account=account, con_id=CON_CL, exec_id=make_exec_id(first_seq, rev=offset + 1))
        fill.exec_role = role
        fill.ib_perm_id = COMBO_PERM_ID
        fills.append(fill)
    session.flush()
    return fills


# --------------------------------------------------------------------------
# executions:assign
# --------------------------------------------------------------------------


def test_assign_links_fills_records_events_and_sets_the_group_account(
    client: TestClient, db_session: Session, desk: Desk, published: list[tuple[str, str]]
) -> None:
    body = {"execution_ids": [desk.cl_buy.id, desk.cl_sell.id], "confidence": 0.9, "reason": "opening roll", **WHO}

    response = client.post(f"{BASE}/{desk.target.id}/executions:assign", json=body)

    assert response.status_code == 204
    links = _settled_links(db_session)
    assert links[desk.cl_buy.id] == desk.target.id
    assert links[desk.cl_sell.id] == desk.target.id
    assert _events(db_session) == [
        (desk.cl_buy.id, None, desk.target.id, "assigned"),
        (desk.cl_sell.id, None, desk.target.id, "assigned"),
    ]
    event = db_session.execute(select(TradeGroupExecutionEvent).limit(1)).scalar_one()
    assert (event.source, event.created_by, event.confidence, event.reason) == ("manual", "desk", 0.9, "opening roll")
    link = db_session.get(TradeGroupExecution, (desk.target.id, desk.cl_buy.id))
    assert link is not None
    assert (link.source, link.created_by, link.confidence) == ("manual", "desk", 0.9)
    assert _group_account(db_session, desk.target.id) == desk.main.id
    assert published == [("trades", "trades.changed")]


def test_assigning_a_fill_already_in_the_group_does_nothing(client: TestClient, db_session: Session, desk: Desk) -> None:
    response = client.post(f"{BASE}/{desk.other.id}/executions:assign", json={"execution_ids": [desk.cl_in_other.id], **WHO})

    assert response.status_code == 204
    assert _settled_links(db_session)[desk.cl_in_other.id] == desk.other.id
    assert _events(db_session) == []


def test_assigning_a_fill_from_another_group_is_a_conflict(client: TestClient, db_session: Session, desk: Desk, published: list[tuple[str, str]]) -> None:
    response = client.post(f"{BASE}/{desk.target.id}/executions:assign", json={"execution_ids": [desk.cl_in_other.id], **WHO})

    assert response.status_code == 409
    assert response.json() == {"detail": f"Execution {desk.cl_in_other.id} already assigned"}
    assert _settled_links(db_session)[desk.cl_in_other.id] == desk.other.id
    assert _events(db_session) == []
    assert published == []


def test_force_reassign_moves_the_fill_and_records_where_it_came_from(client: TestClient, db_session: Session, desk: Desk) -> None:
    body = {"execution_ids": [desk.cl_in_other.id], "force_reassign": True, **WHO}

    response = client.post(f"{BASE}/{desk.target.id}/executions:assign", json=body)

    assert response.status_code == 204
    assert _settled_links(db_session)[desk.cl_in_other.id] == desk.target.id
    assert _events(db_session) == [(desk.cl_in_other.id, desk.other.id, desk.target.id, "reassigned")]


@pytest.mark.parametrize(
    ("path_group", "body_overrides", "status", "detail"),
    [
        ("target", {"source": "spreadsheet"}, 400, "Invalid source"),
        ("missing", {}, 404, "Trade group not found"),
        ("target", {"execution_ids": [MISSING_ID]}, 404, "One or more executions not found"),
    ],
)
def test_assign_rejects_bad_input(  # noqa: PLR0913
    client: TestClient, db_session: Session, desk: Desk, path_group: str, body_overrides: dict, status: int, detail: str
) -> None:
    group_id = desk.target.id if path_group == "target" else MISSING_ID
    body = {"execution_ids": [desk.cl_buy.id], **WHO, **body_overrides}

    response = client.post(f"{BASE}/{group_id}/executions:assign", json=body)

    assert response.status_code == status
    assert response.json() == {"detail": detail}
    assert desk.cl_buy.id not in _settled_links(db_session)


# --------------------------------------------------------------------------
# executions:unassign and trade-group:reassign
# --------------------------------------------------------------------------


def test_unassign_removes_only_this_groups_links(client: TestClient, db_session: Session, desk: Desk, published: list[tuple[str, str]]) -> None:
    client.post(f"{BASE}/{desk.target.id}/executions:assign", json={"execution_ids": [desk.cl_buy.id], **WHO})
    published.clear()

    # cl_in_other belongs to another group, so naming it here leaves it alone.
    body = {"execution_ids": [desk.cl_buy.id, desk.cl_in_other.id], "reason": "wrong group", **WHO}
    response = client.post(f"{BASE}/{desk.target.id}/executions:unassign", json=body)

    assert response.status_code == 204
    links = _settled_links(db_session)
    assert desk.cl_buy.id not in links
    assert links[desk.cl_in_other.id] == desk.other.id
    assert _events(db_session)[-1] == (desk.cl_buy.id, desk.target.id, None, "unassigned")
    assert published == [("trades", "trades.changed")]


def test_unassign_rejects_an_invalid_source_and_an_unknown_group(client: TestClient, desk: Desk) -> None:
    bad_source = client.post(f"{BASE}/{desk.other.id}/executions:unassign", json={"execution_ids": [desk.cl_in_other.id], "source": "x", "created_by": "desk"})
    no_group = client.post(f"{BASE}/{MISSING_ID}/executions:unassign", json={"execution_ids": [desk.cl_in_other.id], **WHO})

    assert (bad_source.status_code, bad_source.json()) == (400, {"detail": "Invalid source"})
    assert (no_group.status_code, no_group.json()) == (404, {"detail": "Trade group not found"})


def test_reassign_moves_a_fill_without_needing_force(client: TestClient, db_session: Session, desk: Desk, published: list[tuple[str, str]]) -> None:
    body = {"to_trade_group_id": desk.target.id, "reason": "rolled", **WHO}

    response = client.post(f"/api/v1/trade-executions/{desk.cl_in_other.id}/trade-group:reassign", json=body)

    assert response.status_code == 204
    assert _settled_links(db_session)[desk.cl_in_other.id] == desk.target.id
    assert _events(db_session) == [(desk.cl_in_other.id, desk.other.id, desk.target.id, "reassigned")]
    assert published == [("trades", "trades.changed")]


# --------------------------------------------------------------------------
# positions:assign / positions:unassign
# --------------------------------------------------------------------------


def test_assign_position_fans_out_to_its_settled_and_live_fills(client: TestClient, db_session: Session, desk: Desk, published: list[tuple[str, str]]) -> None:
    live_new = make_live_execution(db_session, account=desk.main, con_id=CON_CL, exec_id=make_exec_id(41000010))
    live_tagged = make_live_execution(db_session, account=desk.main, con_id=CON_CL, exec_id=make_exec_id(41000011), group=desk.other)
    live_ng = make_live_execution(db_session, account=desk.main, con_id=CON_NG, exec_id=make_exec_id(41000012))

    body = {"positions": [{"account_id": desk.main.id, "con_id": CON_CL}], "confidence": 0.5, **WHO}
    response = client.post(f"{BASE}/{desk.target.id}/positions:assign", json=body)

    assert response.status_code == 204
    links = _settled_links(db_session)
    # Every CL fill in the account moves here, including the one in another group (no 409).
    assert {links[e.id] for e in (desk.cl_buy, desk.cl_sell, desk.cl_in_other)} == {desk.target.id}
    assert desk.ng_fill.id not in links
    assert sorted(_events(db_session)) == sorted(
        [
            (desk.cl_buy.id, None, desk.target.id, "assigned"),
            (desk.cl_sell.id, None, desk.target.id, "assigned"),
            (desk.cl_in_other.id, desk.other.id, desk.target.id, "reassigned"),
        ]
    )
    live = _live_links(db_session)
    assert live[live_new.ib_exec_id].trade_group_id == desk.target.id
    assert live[live_tagged.ib_exec_id].trade_group_id == desk.target.id
    assert live_ng.ib_exec_id not in live
    added = live[live_new.ib_exec_id]
    assert (added.account_id, added.con_id, added.source, added.created_by, added.confidence) == (desk.main.id, CON_CL, "manual", "desk", 0.5)
    assert _group_account(db_session, desk.target.id) == desk.main.id
    assert published == [("positions", "positions.changed"), ("trades", "trades.changed")]


def test_unassign_position_removes_its_settled_and_live_links_from_this_group(
    client: TestClient, db_session: Session, desk: Desk, published: list[tuple[str, str]]
) -> None:
    live_cl = make_live_execution(db_session, account=desk.main, con_id=CON_CL, exec_id=make_exec_id(41000020), group=desk.target)
    live_other = make_live_execution(db_session, account=desk.main, con_id=CON_CL, exec_id=make_exec_id(41000021), group=desk.other)
    client.post(f"{BASE}/{desk.target.id}/executions:assign", json={"execution_ids": [desk.cl_buy.id, desk.ng_fill.id], **WHO})
    published.clear()

    body = {"positions": [{"account_id": desk.main.id, "con_id": CON_CL}], "reason": "closed out", **WHO}
    response = client.post(f"{BASE}/{desk.target.id}/positions:unassign", json=body)

    assert response.status_code == 204
    links = _settled_links(db_session)
    assert desk.cl_buy.id not in links
    assert links[desk.ng_fill.id] == desk.target.id  # a different position stays
    assert links[desk.cl_in_other.id] == desk.other.id  # another group's link stays
    assert _events(db_session)[-1] == (desk.cl_buy.id, desk.target.id, None, "unassigned")
    live = _live_links(db_session)
    assert live_cl.ib_exec_id not in live
    assert live[live_other.ib_exec_id].trade_group_id == desk.other.id
    assert published == [("positions", "positions.changed"), ("trades", "trades.changed")]


def test_position_routes_reject_an_invalid_source_and_an_unknown_group(client: TestClient, desk: Desk) -> None:
    positions = [{"account_id": desk.main.id, "con_id": CON_CL}]
    for route in ("positions:assign", "positions:unassign"):
        bad_source = client.post(f"{BASE}/{desk.target.id}/{route}", json={"positions": positions, "source": "x", "created_by": "desk"})
        no_group = client.post(f"{BASE}/{MISSING_ID}/{route}", json={"positions": positions, **WHO})

        assert (bad_source.status_code, bad_source.json()) == (400, {"detail": "Invalid source"})
        assert (no_group.status_code, no_group.json()) == (404, {"detail": "Trade group not found"})


# --------------------------------------------------------------------------
# live-executions:assign / live-executions:unassign
# --------------------------------------------------------------------------


def test_assigning_one_combo_leg_tags_the_whole_combo(client: TestClient, db_session: Session, desk: Desk, published: list[tuple[str, str]]) -> None:
    summary, leg_a, leg_b = _combo(db_session, desk.lsc, 41000030)
    unrelated = make_live_execution(db_session, account=desk.lsc, con_id=CON_CL, exec_id=make_exec_id(41000031))

    body = {"ib_exec_ids": [leg_a.ib_exec_id], "confidence": 0.7, **WHO}
    response = client.post(f"{BASE}/{desk.target.id}/live-executions:assign", json=body)

    assert response.status_code == 204
    live = _live_links(db_session)
    assert {eid for eid, link in live.items() if link.trade_group_id == desk.target.id} == {summary.ib_exec_id, leg_a.ib_exec_id, leg_b.ib_exec_id}
    assert unrelated.ib_exec_id not in live
    link = live[leg_a.ib_exec_id]
    assert (link.account_id, link.con_id, link.source, link.created_by, link.confidence) == (desk.lsc.id, CON_CL, "manual", "desk", 0.7)
    assert _events(db_session) == []  # live links write no audit rows
    assert _group_account(db_session, desk.target.id) == desk.lsc.id
    assert published == [("trades", "trades.changed"), ("positions", "positions.changed")]


def test_assigning_a_live_fill_tagged_elsewhere_moves_it(client: TestClient, db_session: Session, desk: Desk) -> None:
    fill = make_live_execution(db_session, account=desk.main, con_id=CON_CL, exec_id=make_exec_id(41000040), group=desk.other)

    response = client.post(f"{BASE}/{desk.target.id}/live-executions:assign", json={"ib_exec_ids": [fill.ib_exec_id], **WHO})

    assert response.status_code == 204
    live = _live_links(db_session)
    assert len(live) == 1
    assert live[fill.ib_exec_id].trade_group_id == desk.target.id


def test_assigning_an_unknown_live_fill_is_not_found(client: TestClient, db_session: Session, desk: Desk) -> None:
    known = make_live_execution(db_session, account=desk.main, con_id=CON_CL, exec_id=make_exec_id(41000050))
    unknown = make_exec_id(41000051)

    response = client.post(f"{BASE}/{desk.target.id}/live-executions:assign", json={"ib_exec_ids": [known.ib_exec_id, unknown], **WHO})

    assert response.status_code == 404
    assert response.json() == {"detail": f"Unknown live execution(s): {unknown}"}
    assert _live_links(db_session) == {}


def test_unassigning_one_combo_leg_untags_the_whole_combo(client: TestClient, db_session: Session, desk: Desk, published: list[tuple[str, str]]) -> None:
    summary, leg_a, leg_b = _combo(db_session, desk.main, 41000060)
    other_fill = make_live_execution(db_session, account=desk.main, con_id=CON_CL, exec_id=make_exec_id(41000061), group=desk.target)
    client.post(f"{BASE}/{desk.target.id}/live-executions:assign", json={"ib_exec_ids": [summary.ib_exec_id], **WHO})
    published.clear()

    # An id with no live fill is ignored rather than rejected.
    body = {"ib_exec_ids": [leg_b.ib_exec_id, make_exec_id(41000062)], **WHO}
    response = client.post(f"{BASE}/{desk.target.id}/live-executions:unassign", json=body)

    assert response.status_code == 204
    live = _live_links(db_session)
    assert not {summary.ib_exec_id, leg_a.ib_exec_id, leg_b.ib_exec_id} & live.keys()
    assert live[other_fill.ib_exec_id].trade_group_id == desk.target.id
    assert published == [("trades", "trades.changed"), ("positions", "positions.changed")]


def test_live_routes_reject_an_invalid_source_and_an_unknown_group(client: TestClient, db_session: Session, desk: Desk) -> None:
    fill = make_live_execution(db_session, account=desk.main, con_id=CON_CL, exec_id=make_exec_id(41000070))
    for route in ("live-executions:assign", "live-executions:unassign"):
        bad_source = client.post(f"{BASE}/{desk.target.id}/{route}", json={"ib_exec_ids": [fill.ib_exec_id], "source": "x", "created_by": "desk"})
        no_group = client.post(f"{BASE}/{MISSING_ID}/{route}", json={"ib_exec_ids": [fill.ib_exec_id], **WHO})

        assert (bad_source.status_code, bad_source.json()) == (400, {"detail": "Invalid source"})
        assert (no_group.status_code, no_group.json()) == (404, {"detail": "Trade group not found"})


# --------------------------------------------------------------------------
# DELETE /trade-groups/{id}
# --------------------------------------------------------------------------


def test_delete_unassigns_fills_with_events_and_removes_links(client: TestClient, db_session: Session, desk: Desk, published: list[tuple[str, str]]) -> None:
    live = make_live_execution(db_session, account=desk.main, con_id=CON_CL, exec_id=make_exec_id(41000080), group=desk.other)
    db_session.add(TradeGroupLink(parent_trade_group_id=desk.other.id, child_trade_group_id=desk.target.id, link_type="roll_from", created_by="desk"))
    db_session.flush()
    other_id = desk.other.id

    response = client.delete(f"{BASE}/{other_id}", params={"created_by": "desk", "reason": "merged"})

    assert response.status_code == 204
    assert db_session.get(TradeGroup, other_id) is None
    assert desk.cl_in_other.id not in _settled_links(db_session)
    # The audit row keeps the execution; its from-group FK is SET NULL once the group is gone.
    assert _events(db_session) == [(desk.cl_in_other.id, None, None, "unassigned")]
    assert live.ib_exec_id not in _live_links(db_session)
    assert db_session.execute(select(TradeGroupLink)).scalars().all() == []
    assert db_session.get(TradeGroup, desk.target.id) is not None
    assert published == []


def test_delete_rejects_an_invalid_source(client: TestClient, db_session: Session, desk: Desk) -> None:
    response = client.delete(f"{BASE}/{desk.other.id}", params={"source": "x"})

    assert (response.status_code, response.json()) == (400, {"detail": "Invalid source"})
    assert db_session.get(TradeGroup, desk.other.id) is not None


# --------------------------------------------------------------------------
# GET /trade-groups/{id}/timeline
# --------------------------------------------------------------------------


def test_timeline_reports_fills_audit_events_and_links(client: TestClient, db_session: Session, desk: Desk) -> None:
    leg = make_execution(db_session, group=None, account=desk.main, con_id=CON_CL, exec_id=make_exec_id(41000090), exec_role="leg")
    client.post(f"{BASE}/{desk.target.id}/executions:assign", json={"execution_ids": [desk.cl_buy.id, desk.cl_sell.id, leg.id], **WHO})
    client.post(f"/api/v1/trade-executions/{desk.cl_in_other.id}/trade-group:reassign", json={"to_trade_group_id": desk.target.id, **WHO})
    client.post(f"{BASE}/{desk.target.id}/executions:unassign", json={"execution_ids": [desk.cl_sell.id], "reason": "mistag", **WHO})
    db_session.add(TradeGroupLink(parent_trade_group_id=desk.target.id, child_trade_group_id=desk.other.id, link_type="roll_from", created_by="desk"))
    db_session.flush()

    response = client.get(f"{BASE}/{desk.target.id}/timeline")

    assert response.status_code == 200
    payload = response.json()
    assert payload["trade_group_id"] == desk.target.id
    events = payload["events"]
    assert [e["occurred_at"] for e in events] == sorted(e["occurred_at"] for e in events)
    by_id = {e["event_id"]: e for e in events}

    # One row per fill still in the group, typed by side and role.
    assert by_id[f"assign-{desk.cl_buy.id}"]["event_type"] == "entry_execution"
    assert by_id[f"assign-{leg.id}"]["event_type"] == "adjustment_execution"
    assert by_id[f"assign-{desk.cl_in_other.id}"]["event_type"] == "entry_execution"
    assert f"assign-{desk.cl_sell.id}" not in by_id
    buy = by_id[f"assign-{desk.cl_buy.id}"]
    assert buy["provenance"] == {"source": "manual", "created_by": "desk", "confidence": None}
    assert buy["metadata"] == {"exec_role": "standalone"}
    assert buy["summary"] == f"Execution {desk.cl_buy.id} BUY qty=1.0"

    # One row per audit event touching the group. Plain "assigned" events read as adjustments.
    audit = sorted((e["execution_id"], e["event_type"], e["related_trade_group_id"]) for e in events if e["event_id"].startswith("event-"))
    assert audit == sorted(
        [
            (desk.cl_buy.id, "adjustment_execution", None),
            (desk.cl_sell.id, "adjustment_execution", None),
            (leg.id, "adjustment_execution", None),
            (desk.cl_in_other.id, "execution_reassigned_in", desk.other.id),
            (desk.cl_sell.id, "execution_unassigned", None),
        ]
    )
    unassigned = next(e for e in events if e["event_type"] == "execution_unassigned")
    assert unassigned["metadata"] == {"reason": "mistag"}
    assert unassigned["summary"] == f"Execution {desk.cl_sell.id} unassigned"

    (link,) = [e for e in events if e["event_id"].startswith("link-")]
    assert (link["event_type"], link["related_trade_group_id"], link["execution_id"]) == ("roll_linked", desk.other.id, None)
    assert link["summary"] == f"Trade Group {desk.target.id} roll_from {desk.other.id}"
    assert link["metadata"] == {"link_type": "roll_from"}


def test_timeline_shows_a_fill_moved_out_from_the_other_side(client: TestClient, desk: Desk) -> None:
    client.post(f"/api/v1/trade-executions/{desk.cl_in_other.id}/trade-group:reassign", json={"to_trade_group_id": desk.target.id, **WHO})

    events = client.get(f"{BASE}/{desk.other.id}/timeline").json()["events"]

    assert [(e["event_type"], e["execution_id"], e["related_trade_group_id"]) for e in events] == [
        ("execution_reassigned_out", desk.cl_in_other.id, desk.target.id),
    ]


def test_timeline_for_an_unknown_group_is_not_found(client: TestClient) -> None:
    response = client.get(f"{BASE}/{MISSING_ID}/timeline")

    assert (response.status_code, response.json()) == (404, {"detail": "Trade group not found"})
