"""Futures routes read through the request's injected session (`Depends(get_db)`)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from src.api.deps import get_db
from src.api.main import app
from src.models import ContractRef, LatestFutures, LatestFuturesOptions
from src.utils.time import exchange_today

# A symbol no seed data uses, so the routes see only the rows these tests add.
SYMBOL = "ZQX"
FUT_CON_ID = 400000009
FOP_CON_ID = 400000010


@pytest.fixture
def client(db_session: Session) -> Iterator[TestClient]:
    """A TestClient whose requests run inside the test's rolled-back session."""
    app.dependency_overrides[get_db] = lambda: db_session
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)


def _contract(session: Session, *, con_id: int, sec_type: str, **fields: object) -> None:
    session.add(ContractRef(con_id=con_id, symbol=SYMBOL, sec_type=sec_type, exchange="NYMEX", currency="USD", **fields))
    session.flush()


def _expiry(days_out: int) -> str:
    return (exchange_today() + timedelta(days=days_out)).strftime("%Y%m%d")


def test_term_structure_returns_the_latest_quote_for_each_future(client: TestClient, db_session: Session) -> None:
    _contract(db_session, con_id=FUT_CON_ID, sec_type="FUT", contract_month="203001", contract_expiry=_expiry(30))
    db_session.add(LatestFutures(con_id=FUT_CON_ID, last=71.25, market_ts=datetime(2026, 11, 27, 20, 0, tzinfo=UTC)))
    db_session.flush()

    response = client.get(f"/api/v1/futures/{SYMBOL.lower()}/term-structure")

    assert response.status_code == 200
    (row,) = response.json()
    assert (row["con_id"], row["last"], row["dte"]) == (FUT_CON_ID, 71.25, 30)


def test_options_filter_by_underlying_month_and_dte(client: TestClient, db_session: Session) -> None:
    _contract(db_session, con_id=FUT_CON_ID, sec_type="FUT", contract_month="203001", contract_expiry=_expiry(30))
    _contract(
        db_session,
        con_id=FOP_CON_ID,
        sec_type="FOP",
        contract_expiry=_expiry(20),
        strike=70.0,
        right="C",
        underlying_con_id=FUT_CON_ID,
    )
    db_session.add(LatestFuturesOptions(con_id=FOP_CON_ID, last=1.5, market_ts=datetime(2026, 11, 27, 20, 0, tzinfo=UTC)))
    db_session.flush()

    in_range = client.get(f"/api/v1/futures/{SYMBOL}/options", params={"underlying_month": "203001", "dte_lte": 25})
    out_of_range = client.get(f"/api/v1/futures/{SYMBOL}/options", params={"dte_gte": 21})

    assert in_range.status_code == 200
    assert [(row["con_id"], row["last"]) for row in in_range.json()] == [(FOP_CON_ID, 1.5)]
    assert out_of_range.json() == []
