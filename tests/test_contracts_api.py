"""GET /contracts/lookup: DB hits return contracts; a miss queues one contracts.sync job."""

from __future__ import annotations

import datetime as dt
import socket
from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.api.deps import get_db
from src.api.main import app
from src.models import Job
from src.services.jobs import JOB_TYPE_CONTRACTS_SYNC
from tests.trade_group_factories import make_contract

CON_KNOWN = 345678901
KNOWN_SYMBOL = "ZZKNOWN"
UNKNOWN_SYMBOL = "ZZUNKNOWN"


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
def no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    """Applied after the client starts; any new socket from here on would be a broker call."""

    def refuse(*_: Any, **__: Any) -> None:
        raise AssertionError("contract lookup must not open a network connection")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)


def _contracts_sync_job_count(session: Session) -> int:
    return session.execute(select(func.count(Job.id)).where(Job.job_type == JOB_TYPE_CONTRACTS_SYNC)).scalar_one()


def _expiry_in(days: int) -> str:
    return (dt.date.today() + dt.timedelta(days=days)).strftime("%Y%m%d")


def test_known_symbol_returns_contracts_and_queues_nothing(client: TestClient, db_session: Session, no_network: None) -> None:
    contract = make_contract(db_session, con_id=CON_KNOWN, symbol=KNOWN_SYMBOL, local_symbol="ZZKNOWNK6")
    contract.contract_expiry = _expiry_in(60)
    db_session.flush()
    before = _contracts_sync_job_count(db_session)

    response = client.get("/api/v1/contracts/lookup", params={"symbol": KNOWN_SYMBOL.lower(), "sec_type": "FUT"})

    assert response.status_code == 200, response.text
    body = response.json()
    assert (body["symbol"], body["sec_type"]) == (KNOWN_SYMBOL, "FUT")
    assert [c["con_id"] for c in body["contracts"]] == [CON_KNOWN]
    assert body["contracts"][0]["local_symbol"] == "ZZKNOWNK6"
    assert body["pending_job_id"] is None
    assert body["message"] is None
    assert _contracts_sync_job_count(db_session) == before


def test_contracts_inside_min_days_to_expiry_are_skipped(client: TestClient, db_session: Session, no_network: None) -> None:
    contract = make_contract(db_session, con_id=CON_KNOWN, symbol=KNOWN_SYMBOL)
    contract.contract_expiry = _expiry_in(3)
    db_session.flush()

    near = client.get("/api/v1/contracts/lookup", params={"symbol": KNOWN_SYMBOL, "sec_type": "FUT", "min_days_to_expiry": 0})
    assert [c["con_id"] for c in near.json()["contracts"]] == [CON_KNOWN]

    far = client.get("/api/v1/contracts/lookup", params={"symbol": KNOWN_SYMBOL, "sec_type": "FUT", "min_days_to_expiry": 10})
    assert far.json()["contracts"] == []
    assert far.json()["pending_job_id"] is not None


def test_unknown_symbol_queues_one_contracts_sync_job(client: TestClient, db_session: Session, no_network: None) -> None:
    before = _contracts_sync_job_count(db_session)

    response = client.get("/api/v1/contracts/lookup", params={"symbol": UNKNOWN_SYMBOL, "sec_type": "STK"})

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["contracts"] == []
    assert _contracts_sync_job_count(db_session) == before + 1
    job = db_session.get(Job, body["pending_job_id"])
    assert job is not None
    assert job.status == "queued"
    assert job.source == "contract-lookup"
    assert job.payload == {"specs": [{"symbol": UNKNOWN_SYMBOL, "sec_type": "STK", "exchange": "SMART"}]}
    assert f"#{job.id}" in body["message"]


@pytest.mark.parametrize(
    "params",
    [
        {"symbol": KNOWN_SYMBOL, "sec_type": "BOND"},
        {"symbol": KNOWN_SYMBOL, "sec_type": "OPT", "right": "X"},
        {"symbol": "", "sec_type": "FUT"},
        {"sec_type": "FUT"},
        {"symbol": KNOWN_SYMBOL, "sec_type": "FUT", "min_days_to_expiry": -1},
    ],
)
def test_invalid_params_are_rejected(client: TestClient, params: dict[str, Any]) -> None:
    assert client.get("/api/v1/contracts/lookup", params=params).status_code == 422


def test_unparseable_contract_month_is_a_400_and_queues_nothing(client: TestClient, db_session: Session) -> None:
    before = _contracts_sync_job_count(db_session)

    response = client.get("/api/v1/contracts/lookup", params={"symbol": KNOWN_SYMBOL, "sec_type": "FUT", "contract_month": "someday"})

    assert response.status_code == 400
    assert "contract_month" in response.json()["detail"]
    assert _contracts_sync_job_count(db_session) == before
