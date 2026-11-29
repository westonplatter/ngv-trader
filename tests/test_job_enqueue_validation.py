"""enqueue_job checks each payload against its job type's model, and POST /jobs answers 400 for a bad one."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.api.deps import get_db
from src.api.main import app
from src.models import Job
from src.services import jobs as jobs_module
from src.services.errors import ServiceError
from src.services.jobs import (
    JOB_TYPE_CONTRACTS_QUALIFY_AND_SNAPSHOT,
    JOB_TYPE_CONTRACTS_SYNC,
    JOB_TYPE_INTRADAY_SYNC_TWS,
    JOB_TYPE_OPTION_METRICS_SYNC_TWS,
    JOB_TYPE_TRADES_FLEXQUERY_FETCH_REPORT,
    JOB_TYPE_TRADES_SYNC_FLEXQUERY,
    JOB_TYPE_WATCHLIST_ADD_INSTRUMENT,
    PAYLOAD_MODELS,
    enqueue_job,
    enqueue_job_if_idle,
)
from src.services.ui_events import broadcaster
from src.workers.jobs import get_handler


@pytest.fixture
def client(db_session: Session, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    monkeypatch.setattr(broadcaster, "publish", lambda event: None)
    app.dependency_overrides[get_db] = lambda: db_session
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)


def _job_count(session: Session) -> int:
    return session.execute(select(func.count(Job.id))).scalar_one()


def _enqueue(session: Session, job_type: str, payload: dict) -> Job:
    return enqueue_job(session=session, job_type=job_type, payload=payload, source="test", request_text=None)


def test_every_job_type_the_worker_handles_has_a_payload_model() -> None:
    job_types = {value for name, value in vars(jobs_module).items() if name.startswith("JOB_TYPE_")}
    handled = {job_type for job_type in job_types if get_handler(job_type) is not None}
    assert len(handled) == 18
    assert handled <= set(PAYLOAD_MODELS)


def test_stored_payload_is_cleaned_and_keeps_only_sent_keys(db_session: Session) -> None:
    job = _enqueue(
        db_session, JOB_TYPE_WATCHLIST_ADD_INSTRUMENT, {"watch_list_id": "5", "symbol": " cl ", "sec_type": "fut", "exchange": "nymex", "strike": "70.5"}
    )
    assert job.payload == {"watch_list_id": 5, "symbol": "CL", "sec_type": "FUT", "exchange": "NYMEX", "strike": 70.5}

    job = _enqueue(db_session, JOB_TYPE_TRADES_SYNC_FLEXQUERY, {"days": 7, "start_date": "2026-06-01", "end_date": "2026-06-30"})
    assert job.payload == {"days": 7, "start_date": "2026-06-01", "end_date": "2026-06-30"}

    job = _enqueue(db_session, JOB_TYPE_CONTRACTS_SYNC, {"specs": [{"symbol": "ES", "sec_type": "FUT", "exchange": "CME"}]})
    assert job.payload == {"specs": [{"symbol": "ES", "sec_type": "FUT", "exchange": "CME"}]}


@pytest.mark.parametrize("job_type", [JOB_TYPE_INTRADAY_SYNC_TWS, JOB_TYPE_OPTION_METRICS_SYNC_TWS])
def test_overlay_syncs_accept_the_account_code_the_positions_api_sends(db_session: Session, job_type: str) -> None:
    assert _enqueue(db_session, job_type, {"account_code": "U1234567"}).payload == {"account_code": "U1234567"}


@pytest.mark.parametrize(
    ("job_type", "payload", "message"),
    [
        ("no.such.job", {}, "Unknown job type: no.such.job"),
        (JOB_TYPE_WATCHLIST_ADD_INSTRUMENT, {"watch_list_id": 5}, "symbol: Field required"),
        (JOB_TYPE_INTRADAY_SYNC_TWS, {"prot": 4001}, "prot: Extra inputs are not permitted"),
        (JOB_TYPE_CONTRACTS_SYNC, {"specs": [{"symbol": "ES"}]}, "specs.0.exchange: Field required"),
        (JOB_TYPE_TRADES_FLEXQUERY_FETCH_REPORT, {"token_id": 3}, "reference_code: Field required"),
        (JOB_TYPE_TRADES_SYNC_FLEXQUERY, {"start_date": "June 1"}, "start_date"),
        (JOB_TYPE_CONTRACTS_QUALIFY_AND_SNAPSHOT, {"symbol": "LO"}, "Missing required fields"),
    ],
    ids=["unknown-type", "missing-field", "unknown-key", "nested-spec", "flex-fetch", "bad-date", "qualify-spec"],
)
def test_bad_payloads_are_rejected_before_queueing(db_session: Session, job_type: str, payload: dict, message: str) -> None:
    before = _job_count(db_session)
    with pytest.raises(ServiceError, match=message):
        _enqueue(db_session, job_type, payload)
    assert _job_count(db_session) == before


def test_enqueue_if_idle_validates_too(db_session: Session) -> None:
    with pytest.raises(ServiceError, match="con_ids"):
        enqueue_job_if_idle(session=db_session, job_type=JOB_TYPE_CONTRACTS_QUALIFY_AND_SNAPSHOT, payload={"con_ids": "7"}, source="test", request_text=None)


def test_post_jobs_answers_400_for_a_bad_payload(client: TestClient, db_session: Session) -> None:
    before = _job_count(db_session)

    response = client.post("/api/v1/jobs", json={"job_type": JOB_TYPE_INTRADAY_SYNC_TWS, "payload": {"prot": 4001}})
    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid payload for intraday.sync.tws: prot: Extra inputs are not permitted"}

    response = client.post("/api/v1/jobs", json={"job_type": "no.such.job"})
    assert response.status_code == 400
    assert response.json() == {"detail": "Unknown job type: no.such.job"}

    assert _job_count(db_session) == before


def test_post_jobs_queues_a_good_payload(client: TestClient) -> None:
    response = client.post("/api/v1/jobs", json={"job_type": JOB_TYPE_INTRADAY_SYNC_TWS, "payload": {"client_id": "50"}})
    assert response.status_code == 201
    assert response.json()["payload"] == {"client_id": 50}
