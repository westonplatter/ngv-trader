"""Generic job queue primitives."""

from __future__ import annotations

from datetime import timedelta

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.domain.enums import JobStatus
from src.models import Job
from src.services.errors import ServiceError
from src.services.job_payloads import (
    ContractsChainSync,
    ContractsQualifyAndSnapshot,
    ContractsSync,
    ContractsSyncActivated,
    FlexFanOut,
    FlexFetchReport,
    FlexInitiateRequest,
    JobPayload,
    MarketDataFuturesOptions,
    MarketDataFuturesPrices,
    MarketDataSnapshot,
    TradesSyncTws,
    TwsOverlaySync,
    TwsPayload,
    WatchlistAddInstrument,
    WatchlistQuotesRefresh,
)
from src.utils.time import now_utc

JOB_STATUS_QUEUED = JobStatus.QUEUED
JOB_STATUS_RUNNING = JobStatus.RUNNING
JOB_STATUS_COMPLETED = JobStatus.COMPLETED
JOB_STATUS_FAILED = JobStatus.FAILED


class JobDeferred(Exception):  # noqa: N818 — a control signal, not an error
    """A handler is not finished, but nothing has gone wrong: check back later.

    Raised when a job waits on something external that is merely slow — an IBKR
    Flex statement still being generated, say. The worker requeues the job after
    ``retry_after_seconds`` **without** counting an attempt: waiting is the
    expected path and must not consume the failure budget that exists for real
    errors. Handlers bound their own polling so a permanently stuck job still
    terminates.
    """

    def __init__(self, reason: str, retry_after_seconds: int) -> None:
        super().__init__(reason)
        self.reason = reason
        self.retry_after_seconds = retry_after_seconds


JOB_TYPE_POSITIONS_SYNC_TWS = "positions.sync.tws"
JOB_TYPE_POSITIONS_SYNC_FLEXQUERY = "positions.sync.flexquery"
JOB_TYPE_POSITIONS_FLEXQUERY_INITIATE_REQUEST = "positions.flexquery.initiate_request"
JOB_TYPE_POSITIONS_FLEXQUERY_FETCH_REPORT = "positions.flexquery.fetch_report"
JOB_TYPE_TRADES_SYNC_TWS = "trades.sync.tws"
# Kept as an entrypoint: enqueuing it fans out to one initiate_request per
# active token. The two phases below do the actual work.
JOB_TYPE_TRADES_SYNC_FLEXQUERY = "trades.sync.flexquery"
JOB_TYPE_TRADES_FLEXQUERY_INITIATE_REQUEST = "trades.flexquery.initiate_request"
JOB_TYPE_TRADES_FLEXQUERY_FETCH_REPORT = "trades.flexquery.fetch_report"
JOB_TYPE_CONTRACTS_SYNC = "contracts.sync"
JOB_TYPE_ORDER_SUBMIT = "order.submit"
JOB_TYPE_ORDER_FETCH_SYNC = "order.fetch_sync"
JOB_TYPE_ORDER_CANCEL = "order.cancel"
JOB_TYPE_WATCHLIST_ADD_INSTRUMENT = "watchlist.add_instrument"
JOB_TYPE_WATCHLIST_QUOTES_REFRESH = "watchlist.quotes_refresh"
JOB_TYPE_CONTRACTS_CHAIN_SYNC = "contracts.chain_sync"
JOB_TYPE_MARKET_DATA_FUTURES_PRICES = "market_data.futures_prices"
JOB_TYPE_MARKET_DATA_FUTURES_OPTIONS = "market_data.futures_options"
JOB_TYPE_MARKET_DATA_SNAPSHOT = "market_data.snapshot"
JOB_TYPE_CONTRACTS_QUALIFY_AND_SNAPSHOT = "contracts.qualify_and_snapshot"
JOB_TYPE_INTRADAY_SYNC_TWS = "intraday.sync.tws"
JOB_TYPE_OPTION_METRICS_SYNC_TWS = "option_metrics.sync.tws"
JOB_TYPE_CONTRACTS_SYNC_ACTIVATED = "contracts.sync_activated"

# The payload model for every job type the worker runs. `order.submit` and
# `order.cancel` have constants but nothing queues them, so they have no model.
PAYLOAD_MODELS: dict[str, type[JobPayload]] = {
    JOB_TYPE_POSITIONS_SYNC_TWS: TwsPayload,
    JOB_TYPE_POSITIONS_SYNC_FLEXQUERY: FlexFanOut,
    JOB_TYPE_POSITIONS_FLEXQUERY_INITIATE_REQUEST: FlexInitiateRequest,
    JOB_TYPE_POSITIONS_FLEXQUERY_FETCH_REPORT: FlexFetchReport,
    JOB_TYPE_TRADES_SYNC_TWS: TradesSyncTws,
    JOB_TYPE_TRADES_SYNC_FLEXQUERY: FlexFanOut,
    JOB_TYPE_TRADES_FLEXQUERY_INITIATE_REQUEST: FlexInitiateRequest,
    JOB_TYPE_TRADES_FLEXQUERY_FETCH_REPORT: FlexFetchReport,
    JOB_TYPE_CONTRACTS_SYNC: ContractsSync,
    JOB_TYPE_ORDER_FETCH_SYNC: TwsPayload,
    JOB_TYPE_WATCHLIST_ADD_INSTRUMENT: WatchlistAddInstrument,
    JOB_TYPE_WATCHLIST_QUOTES_REFRESH: WatchlistQuotesRefresh,
    JOB_TYPE_CONTRACTS_CHAIN_SYNC: ContractsChainSync,
    JOB_TYPE_MARKET_DATA_FUTURES_PRICES: MarketDataFuturesPrices,
    JOB_TYPE_MARKET_DATA_FUTURES_OPTIONS: MarketDataFuturesOptions,
    JOB_TYPE_MARKET_DATA_SNAPSHOT: MarketDataSnapshot,
    JOB_TYPE_CONTRACTS_QUALIFY_AND_SNAPSHOT: ContractsQualifyAndSnapshot,
    JOB_TYPE_INTRADAY_SYNC_TWS: TwsOverlaySync,
    JOB_TYPE_OPTION_METRICS_SYNC_TWS: TwsOverlaySync,
    JOB_TYPE_CONTRACTS_SYNC_ACTIVATED: ContractsSyncActivated,
}


def validate_payload(job_type: str, payload: dict) -> dict:
    """Check a payload against its job type's model and return it as stored.

    Raises ``ServiceError`` (400 from the API) for an unknown job type or a bad
    payload. The stored payload keeps only the keys the caller sent, cleaned up
    (stripped, upper-cased, coerced), so defaults are applied when the job runs.
    """
    model = PAYLOAD_MODELS.get(job_type)
    if model is None:
        raise ServiceError(f"Unknown job type: {job_type}")
    try:
        parsed = model.model_validate(payload)
    except ValidationError as exc:
        problems = "; ".join(f"{'.'.join(str(part) for part in error['loc']) or 'payload'}: {error['msg']}" for error in exc.errors())
        raise ServiceError(f"Invalid payload for {job_type}: {problems}") from exc
    return parsed.model_dump(mode="json", exclude_unset=True)


def enqueue_job(
    session: Session,
    job_type: str,
    payload: dict,
    source: str,
    request_text: str | None,
    max_attempts: int = 3,
) -> Job:
    now = now_utc()
    job = Job(
        job_type=job_type,
        status=JOB_STATUS_QUEUED,
        payload=validate_payload(job_type, payload),
        result=None,
        source=source,
        request_text=request_text,
        attempts=0,
        max_attempts=max_attempts,
        available_at=now,
        created_at=now,
        updated_at=now,
        archived_at=None,
    )
    session.add(job)
    session.flush()
    return job


def enqueue_job_if_idle(
    session: Session,
    job_type: str,
    payload: dict,
    source: str,
    request_text: str | None,
    max_attempts: int = 3,
) -> Job | None:
    stmt = select(Job).where(
        Job.job_type == job_type,
        Job.archived_at.is_(None),
        Job.status.in_((JOB_STATUS_QUEUED, JOB_STATUS_RUNNING)),
    )
    active = session.execute(stmt).scalars().first()
    if active is not None:
        return None
    return enqueue_job(
        session=session,
        job_type=job_type,
        payload=payload,
        source=source,
        request_text=request_text,
        max_attempts=max_attempts,
    )


def claim_next_job(session: Session) -> Job | None:
    now = now_utc()
    stmt = (
        select(Job)
        .where(
            Job.status == JOB_STATUS_QUEUED,
            Job.available_at <= now,
            Job.archived_at.is_(None),
        )
        .order_by(Job.created_at.asc())
        .limit(1)
    )
    job = session.execute(stmt).scalars().first()
    if job is None:
        return None
    job.status = JOB_STATUS_RUNNING
    job.started_at = now
    job.updated_at = now
    session.flush()
    return job


def complete_job(session: Session, job: Job, result: dict) -> None:
    now = now_utc()
    job.status = JOB_STATUS_COMPLETED
    job.result = result
    job.completed_at = now
    job.updated_at = now
    session.flush()


def defer_job(session: Session, job: Job, reason: str, retry_after_seconds: int) -> None:
    """Requeue a job to run later without recording a failure.

    Unlike ``fail_or_retry_job`` this leaves ``attempts`` untouched, so a job
    that legitimately waits on a slow external system keeps its full retry
    budget for actual errors.
    """
    now = now_utc()
    job.status = JOB_STATUS_QUEUED
    job.available_at = now + timedelta(seconds=retry_after_seconds)
    job.last_error = reason
    # Clear the start stamp: a deferred job is waiting, not running, and leaving
    # it set makes the UI tick a run duration against work nobody is doing.
    job.started_at = None
    job.updated_at = now
    session.flush()


def fail_or_retry_job(session: Session, job: Job, error_text: str, retry_delay_seconds: int = 5) -> None:
    now = now_utc()
    job.attempts += 1
    job.last_error = error_text
    job.updated_at = now

    if job.attempts >= job.max_attempts:
        job.status = JOB_STATUS_FAILED
        job.completed_at = now
    else:
        job.status = JOB_STATUS_QUEUED
        job.available_at = now + timedelta(seconds=retry_delay_seconds)
    session.flush()
