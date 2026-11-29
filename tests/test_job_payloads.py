"""How each worker handler reads its job payload today: defaults, required fields, and TWS connection fallbacks.

These pin behavior ahead of plan item 3 (typed job payloads), which replaces the
``payload.get`` calls with one Pydantic model per job type. They check what a
handler passes on to its service and whether it rejects a payload, not the
wording of the error, so they should pass unchanged once the models land.
``tests/test_complexity_refactor_characterization.py`` already covers
``contracts.sync`` specs and the ``watchlist.quotes_refresh`` connection.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import asdict
from datetime import date, timedelta
from types import SimpleNamespace
from typing import Any

import pytest
from ngv_reports_ibkr.flex_client import FlexClientError

from src.data.exchanges import resolve_exchange
from src.services.flex_credentials import FlexCredential
from src.services.jobs import JOB_TYPE_POSITIONS_FLEXQUERY_INITIATE_REQUEST, JOB_TYPE_TRADES_FLEXQUERY_FETCH_REPORT, JobDeferred
from src.services.trade_sync_flexquery import previous_business_day
from src.services.tws_connection import TwsConnection
from src.workers import jobs

ENV_PORT = 4002
OVERRIDES = {"host": "10.0.0.5", "port": 4001, "client_id": 9, "connect_timeout_seconds": 3}
REJECTED = (ValueError, RuntimeError)


class _FakePool:
    def __init__(self) -> None:
        self.connections: list[TwsConnection] = []

    def get(self, conn: TwsConnection) -> str:
        self.connections.append(conn)
        return "fake-ib"


class _Recorder:
    """Stands in for a service function: records its kwargs and returns ``result``."""

    def __init__(self, result: Any) -> None:
        self.result = result
        self.calls: list[dict[str, Any]] = []

    def __call__(self, **kwargs: Any) -> Any:
        self.calls.append(kwargs)
        return self.result

    @property
    def kwargs(self) -> dict[str, Any]:
        (call,) = self.calls
        return {k: v for k, v in call.items() if k not in {"engine", "ib"}}


@pytest.fixture(autouse=True)
def _env_port(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BROKER_TWS_PORT", str(ENV_PORT))


def _run(
    monkeypatch: pytest.MonkeyPatch,
    handler: Callable[..., dict],
    service: str,
    payload: dict[str, Any] | None,
    result: Any = None,
) -> tuple[dict, _Recorder, _FakePool]:
    recorder = _Recorder({"ok": True} if result is None else result)
    monkeypatch.setattr(jobs, service, recorder)
    pool = _FakePool()
    out = handler(SimpleNamespace(id=1, payload=payload), object(), pool)
    return out, recorder, pool


def _rejects(monkeypatch: pytest.MonkeyPatch, handler: Callable[..., dict], service: str, payload: dict[str, Any]) -> None:
    recorder = _Recorder({"ok": True})
    monkeypatch.setattr(jobs, service, recorder)
    with pytest.raises(REJECTED):
        handler(SimpleNamespace(id=1, payload=payload), object(), _FakePool())
    assert recorder.calls == []


WATCHLIST_ADD = {"watch_list_id": 5, "symbol": "cl", "sec_type": "fut", "exchange": "nymex"}

# (handler, service it calls, a minimal valid payload, default client id)
TWS_HANDLERS = [
    pytest.param(jobs.handle_positions_sync_tws, "sync_positions_with_ib", {}, 31, id="positions.sync.tws"),
    pytest.param(jobs.handle_contracts_sync, "sync_contracts_with_ib", {}, 32, id="contracts.sync"),
    pytest.param(jobs.handle_trades_sync_tws, "sync_trades_with_ib", {}, 33, id="trades.sync.tws"),
    pytest.param(jobs.handle_watchlist_add_instrument, "fetch_and_add_instrument_with_ib", WATCHLIST_ADD, 34, id="watchlist.add_instrument"),
    pytest.param(jobs.handle_contracts_chain_sync, "sync_futures_chain", {}, 32, id="contracts.chain_sync"),
    pytest.param(jobs.handle_market_data_futures_prices, "fetch_futures_prices", {}, 35, id="market_data.futures_prices"),
    pytest.param(jobs.handle_market_data_futures_options, "fetch_futures_options", {}, 36, id="market_data.futures_options"),
    pytest.param(jobs.handle_market_data_snapshot, "fetch_snapshot", {}, 37, id="market_data.snapshot"),
    pytest.param(jobs.handle_contracts_qualify_and_snapshot, "sync_contracts_with_ib", {"con_ids": [7]}, 38, id="contracts.qualify_and_snapshot"),
    pytest.param(jobs.handle_contracts_sync_activated, "sync_activated_products_with_ib", {}, 39, id="contracts.sync_activated"),
    pytest.param(jobs.handle_intraday_sync_tws, "run_intraday_sync", {}, 40, id="intraday.sync.tws"),
    pytest.param(jobs.handle_option_metrics_sync_tws, "run_option_metrics_sync", {}, 41, id="option_metrics.sync.tws"),
    pytest.param(jobs.handle_order_fetch_sync, "sync_orders_with_ib", {}, 42, id="order.fetch_sync"),
]


# ── TWS connection ────────────────────────────────────────────────────────────


@pytest.mark.parametrize(("handler", "service", "payload", "client_id"), TWS_HANDLERS)
def test_tws_handler_connection_defaults(monkeypatch: pytest.MonkeyPatch, handler: Callable[..., dict], service: str, payload: dict, client_id: int) -> None:
    _, _, pool = _run(monkeypatch, handler, service, payload)
    assert pool.connections == [TwsConnection("127.0.0.1", ENV_PORT, client_id, 20.0)]


@pytest.mark.parametrize(("handler", "service", "payload", "client_id"), TWS_HANDLERS)
def test_tws_handler_connection_overrides(monkeypatch: pytest.MonkeyPatch, handler: Callable[..., dict], service: str, payload: dict, client_id: int) -> None:
    _, _, pool = _run(monkeypatch, handler, service, {**payload, **OVERRIDES})
    assert pool.connections == [TwsConnection("10.0.0.5", 4001, 9, 3.0)]


@pytest.mark.parametrize(("handler", "service", "payload", "client_id"), TWS_HANDLERS)
def test_tws_handler_needs_a_port(monkeypatch: pytest.MonkeyPatch, handler: Callable[..., dict], service: str, payload: dict, client_id: int) -> None:
    monkeypatch.delenv("BROKER_TWS_PORT")
    _rejects(monkeypatch, handler, service, payload)


def test_a_null_payload_reads_as_empty(monkeypatch: pytest.MonkeyPatch) -> None:
    _, _, pool = _run(monkeypatch, jobs.handle_intraday_sync_tws, "run_intraday_sync", None)
    assert pool.connections == [TwsConnection("127.0.0.1", ENV_PORT, 40, 20.0)]


# ── Results that echo the connection ──────────────────────────────────────────


def test_positions_sync_tws_result(monkeypatch: pytest.MonkeyPatch) -> None:
    out, _, _ = _run(monkeypatch, jobs.handle_positions_sync_tws, "sync_positions_with_ib", {}, result=12)
    assert out == {"fetched_positions_count": 12, **asdict(TwsConnection("127.0.0.1", ENV_PORT, 31, 20.0))}


def test_order_fetch_sync_result(monkeypatch: pytest.MonkeyPatch) -> None:
    out, _, _ = _run(monkeypatch, jobs.handle_order_fetch_sync, "sync_orders_with_ib", {}, result={"orders_seen": 3})
    assert out == {"orders_seen": 3, **asdict(TwsConnection("127.0.0.1", ENV_PORT, 42, 20.0))}


def test_trades_sync_tws_lookback(monkeypatch: pytest.MonkeyPatch) -> None:
    out, recorder, _ = _run(monkeypatch, jobs.handle_trades_sync_tws, "sync_trades_with_ib", {}, result={"fills": 2})
    assert recorder.kwargs == {"lookback_days": 7}
    assert out == {"fills": 2, **asdict(TwsConnection("127.0.0.1", ENV_PORT, 33, 20.0)), "lookback_days": 7}

    out, recorder, _ = _run(monkeypatch, jobs.handle_trades_sync_tws, "sync_trades_with_ib", {"lookback_days": 3}, result={})
    assert recorder.kwargs == {"lookback_days": 3}
    assert out["lookback_days"] == 3


# ── Fields each handler passes on ─────────────────────────────────────────────


def test_watchlist_add_instrument_cleans_and_passes_fields(monkeypatch: pytest.MonkeyPatch) -> None:
    payload = {"watch_list_id": 5, "symbol": " cl ", "sec_type": "fop ", "exchange": " nymex", "contract_month": "202612", "strike": "70.5", "right": "C"}
    _, recorder, _ = _run(monkeypatch, jobs.handle_watchlist_add_instrument, "fetch_and_add_instrument_with_ib", payload)
    assert recorder.kwargs == {
        "watch_list_id": 5,
        "symbol": "CL",
        "sec_type": "FOP",
        "exchange": "NYMEX",
        "contract_month": "202612",
        "strike": 70.5,
        "right": "C",
    }


def test_watchlist_add_instrument_optional_fields_default_to_none(monkeypatch: pytest.MonkeyPatch) -> None:
    _, recorder, _ = _run(monkeypatch, jobs.handle_watchlist_add_instrument, "fetch_and_add_instrument_with_ib", WATCHLIST_ADD)
    assert recorder.kwargs == {
        "watch_list_id": 5,
        "symbol": "CL",
        "sec_type": "FUT",
        "exchange": "NYMEX",
        "contract_month": None,
        "strike": None,
        "right": None,
    }


@pytest.mark.parametrize(
    "change",
    [
        {"watch_list_id": None},
        {"symbol": None},
        {"sec_type": None},
        {"exchange": None},
        {"symbol": "   "},
        {"exchange": ""},
        {"contract_month": 202612},
        {"right": 1},
    ],
    ids=["no-watch-list", "no-symbol", "no-sec-type", "no-exchange", "blank-symbol", "blank-exchange", "contract-month-not-str", "right-not-str"],
)
def test_watchlist_add_instrument_rejects(monkeypatch: pytest.MonkeyPatch, change: dict[str, Any]) -> None:
    payload = {k: v for k, v in {**WATCHLIST_ADD, **change}.items() if v is not None}
    _rejects(monkeypatch, jobs.handle_watchlist_add_instrument, "fetch_and_add_instrument_with_ib", payload)


def test_contracts_chain_sync_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    _, recorder, _ = _run(monkeypatch, jobs.handle_contracts_chain_sync, "sync_futures_chain", {})
    assert recorder.kwargs == {"symbol": "CL", "exchange": resolve_exchange("CL", "FUT"), "currency": "USD", "front_n": 6}


def test_contracts_chain_sync_resolves_the_exchange_for_the_symbol(monkeypatch: pytest.MonkeyPatch) -> None:
    _, recorder, _ = _run(monkeypatch, jobs.handle_contracts_chain_sync, "sync_futures_chain", {"symbol": "NG"})
    assert recorder.kwargs["exchange"] == resolve_exchange("NG", "FUT")


def test_contracts_chain_sync_passes_fields(monkeypatch: pytest.MonkeyPatch) -> None:
    payload = {"symbol": "ES", "exchange": "CME", "currency": "USD", "front_n": 3}
    _, recorder, _ = _run(monkeypatch, jobs.handle_contracts_chain_sync, "sync_futures_chain", payload)
    assert recorder.kwargs == payload


def test_market_data_futures_prices_fields(monkeypatch: pytest.MonkeyPatch) -> None:
    _, recorder, _ = _run(monkeypatch, jobs.handle_market_data_futures_prices, "fetch_futures_prices", {})
    assert recorder.kwargs == {"symbol": "CL", "front_n": 6}

    _, recorder, _ = _run(monkeypatch, jobs.handle_market_data_futures_prices, "fetch_futures_prices", {"symbol": "NG", "front_n": 2})
    assert recorder.kwargs == {"symbol": "NG", "front_n": 2}


OPTION_FILTERS = ("underlying_con_id", "strike_gte", "strike_lte", "dte_lte", "right", "modulus_eq")


def test_market_data_futures_options_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    _, recorder, _ = _run(monkeypatch, jobs.handle_market_data_futures_options, "fetch_futures_options", {})
    assert recorder.kwargs == {"symbol": "CL", "front_n": 6, **dict.fromkeys(OPTION_FILTERS)}


def test_market_data_futures_options_passes_fields(monkeypatch: pytest.MonkeyPatch) -> None:
    payload = {"symbol": "NG", "underlying_con_id": 7, "strike_gte": 3.0, "strike_lte": 4.5, "dte_lte": 30, "right": "P", "modulus_eq": 0.25, "front_n": 2}
    _, recorder, _ = _run(monkeypatch, jobs.handle_market_data_futures_options, "fetch_futures_options", payload)
    assert recorder.kwargs == payload


def test_market_data_snapshot_con_ids(monkeypatch: pytest.MonkeyPatch) -> None:
    _, recorder, _ = _run(monkeypatch, jobs.handle_market_data_snapshot, "fetch_snapshot", {})
    assert recorder.kwargs == {"con_ids": []}

    _, recorder, _ = _run(monkeypatch, jobs.handle_market_data_snapshot, "fetch_snapshot", {"con_ids": [7, 8]})
    assert recorder.kwargs == {"con_ids": [7, 8]}

    _rejects(monkeypatch, jobs.handle_market_data_snapshot, "fetch_snapshot", {"con_ids": 7})


def test_contracts_sync_activated_symbols(monkeypatch: pytest.MonkeyPatch) -> None:
    _, recorder, _ = _run(monkeypatch, jobs.handle_contracts_sync_activated, "sync_activated_products_with_ib", {})
    assert recorder.kwargs == {"symbols": None}

    _, recorder, _ = _run(monkeypatch, jobs.handle_contracts_sync_activated, "sync_activated_products_with_ib", {"symbols": ["CL", "NG"]})
    assert recorder.kwargs == {"symbols": ["CL", "NG"]}


# ── contracts.qualify_and_snapshot ────────────────────────────────────────────

FOP = {"symbol": "LO", "exchange": "NYMEX", "expiration": "20261216", "strike": "70", "right": "C"}


def test_qualify_and_snapshot_by_con_ids(monkeypatch: pytest.MonkeyPatch) -> None:
    out, recorder, _ = _run(
        monkeypatch, jobs.handle_contracts_qualify_and_snapshot, "sync_contracts_with_ib", {"con_ids": [7, "8"]}, result={"unique_con_ids": 2}
    )
    assert [spec.conId for spec in recorder.kwargs["specs"]] == [7, 8]
    assert out == {"sync": {"unique_con_ids": 2}, "snapshot": {}}


def test_qualify_and_snapshot_builds_one_spec(monkeypatch: pytest.MonkeyPatch) -> None:
    out, recorder, _ = _run(monkeypatch, jobs.handle_contracts_qualify_and_snapshot, "sync_contracts_with_ib", FOP, result={"unique_con_ids": 0})
    (spec,) = recorder.kwargs["specs"]
    assert (spec.symbol, spec.secType, spec.exchange, spec.currency, spec.lastTradeDateOrContractMonth, spec.tradingClass, spec.right, spec.strike) == (
        "LO",
        "FOP",
        "NYMEX",
        "USD",
        "20261216",
        "",
        "C",
        70.0,
    )
    assert out == {"sync": {"unique_con_ids": 0}, "snapshot": {}}


def test_qualify_and_snapshot_passes_optional_spec_fields(monkeypatch: pytest.MonkeyPatch) -> None:
    payload = {**FOP, "sec_type": "OPT", "trading_class": "LO1", "currency": "EUR"}
    _, recorder, _ = _run(monkeypatch, jobs.handle_contracts_qualify_and_snapshot, "sync_contracts_with_ib", payload, result={"unique_con_ids": 0})
    (spec,) = recorder.kwargs["specs"]
    assert (spec.secType, spec.tradingClass, spec.currency) == ("OPT", "LO1", "EUR")


@pytest.mark.parametrize("missing", ["symbol", "exchange", "expiration", "strike", "right"])
def test_qualify_and_snapshot_needs_con_ids_or_a_full_spec(monkeypatch: pytest.MonkeyPatch, missing: str) -> None:
    payload = {k: v for k, v in FOP.items() if k != missing}
    _rejects(monkeypatch, jobs.handle_contracts_qualify_and_snapshot, "sync_contracts_with_ib", payload)


# ── FlexQuery phases ──────────────────────────────────────────────────────────


def _credential(token_id: int = 3, name: str = "lp") -> FlexCredential:
    return FlexCredential(token_id=token_id, name=name, token="secret", report_id="656962")  # noqa: S106  # nosec B106 — fixture value


class _Queued:
    """What the handlers enqueue, captured instead of written to the database."""

    def __init__(self) -> None:
        self.jobs: list[dict[str, Any]] = []

    def __call__(self, **kwargs: Any) -> SimpleNamespace:
        self.jobs.append(kwargs)
        return SimpleNamespace(id=100 + len(self.jobs), available_at=None)

    @property
    def payloads(self) -> list[dict[str, Any]]:
        return [job["payload"] for job in self.jobs]


@pytest.fixture
def queued(monkeypatch: pytest.MonkeyPatch) -> _Queued:
    @contextmanager
    def _fake_session(_engine: Any) -> Iterator[SimpleNamespace]:
        yield SimpleNamespace(commit=lambda: None)

    recorder = _Queued()
    monkeypatch.setattr(jobs, "Session", _fake_session)
    monkeypatch.setattr(jobs, "enqueue_job", recorder)
    return recorder


def _call(handler: Callable[..., dict], job: Any) -> dict:
    """Run a FlexQuery handler, which needs neither an engine (its DB calls are faked) nor a TWS pool."""
    return handler(job, object(), None)


def _trailing(days: int) -> tuple[str, str]:
    end = previous_business_day()
    return (end - timedelta(days=days)).isoformat(), end.isoformat()


@pytest.mark.parametrize(
    ("handler", "days"),
    [(jobs.handle_trades_sync_flexquery, 7), (jobs.handle_positions_sync_flexquery, 0)],
    ids=["trades", "positions"],
)
def test_flex_fan_out_default_window(monkeypatch: pytest.MonkeyPatch, queued: _Queued, handler: Callable[..., dict], days: int) -> None:
    monkeypatch.setattr(jobs, "load_active_credentials", lambda engine: [_credential(3, "lp"), _credential(4, "gp")])
    out = _call(handler, SimpleNamespace(id=1, payload={}))

    start, end = _trailing(days)
    assert queued.payloads == [
        {"token_id": 3, "start_date": start, "end_date": end},
        {"token_id": 4, "start_date": start, "end_date": end},
    ]
    assert out["window"] == {"start_date": start, "end_date": end}


def test_flex_fan_out_days_filters_and_explicit_window(monkeypatch: pytest.MonkeyPatch, queued: _Queued) -> None:
    monkeypatch.setattr(jobs, "load_active_credentials", lambda engine: [_credential(3, "lp"), _credential(4, "gp")])

    _call(jobs.handle_trades_sync_flexquery, SimpleNamespace(id=1, payload={"days": 30, "token_id": 4, "account_code": "U1234567"}))
    start, end = _trailing(30)
    assert queued.payloads == [{"token_id": 4, "start_date": start, "end_date": end, "account_code": "U1234567"}]

    queued.jobs.clear()
    _call(jobs.handle_trades_sync_flexquery, SimpleNamespace(id=1, payload={"start_date": "2026-06-01", "end_date": "2026-06-30", "days": 3}))
    assert [(p["start_date"], p["end_date"]) for p in queued.payloads] == [("2026-06-01", "2026-06-30")] * 2


def test_flex_fan_out_unknown_token_is_rejected(monkeypatch: pytest.MonkeyPatch, queued: _Queued) -> None:
    monkeypatch.setattr(jobs, "load_active_credentials", lambda engine: [_credential(3)])
    with pytest.raises(REJECTED):
        _call(jobs.handle_trades_sync_flexquery, SimpleNamespace(id=1, payload={"token_id": 9}))
    assert queued.jobs == []


class _FlexClient:
    def __init__(self, *, reference_code: str = "1000000001", statement_error: Exception | None = None) -> None:
        self.reference_code = reference_code
        self.statement_error = statement_error
        self.sent: list[dict[str, Any]] = []

    def send_flex_request(self, **kwargs: Any) -> str:
        self.sent.append(kwargs)
        return self.reference_code

    def get_flex_statement(self, **kwargs: Any) -> str:
        assert self.statement_error is not None
        raise self.statement_error


def _flex(monkeypatch: pytest.MonkeyPatch, client: _FlexClient) -> list[int]:
    loaded: list[int] = []

    def _load(_engine: Any, token_id: int) -> FlexCredential:
        loaded.append(token_id)
        return _credential(token_id)

    monkeypatch.setattr(jobs, "load_credential_by_id", _load)
    monkeypatch.setattr(jobs, "make_flex_client", lambda **kwargs: client)
    monkeypatch.setattr(jobs, "mark_used", lambda engine, token_id: None)
    return loaded


def test_flex_initiate_queues_the_fetch_with_the_window(monkeypatch: pytest.MonkeyPatch, queued: _Queued) -> None:
    client = _FlexClient()
    loaded = _flex(monkeypatch, client)
    payload = {"token_id": 3, "start_date": "2026-06-01", "end_date": "2026-06-30", "account_code": "U1234567"}

    out = _call(jobs.handle_positions_flexquery_initiate_request, SimpleNamespace(id=1, payload=payload))

    assert loaded == [3]
    (sent,) = client.sent
    assert (sent["date_range"].from_date, sent["date_range"].to_date) == (date(2026, 6, 1), date(2026, 6, 30))
    assert queued.payloads == [
        {"token_id": 3, "reference_code": "1000000001", "start_date": "2026-06-01", "end_date": "2026-06-30", "checks": 0, "account_code": "U1234567"}
    ]
    assert out["span_days"] == 29


def test_flex_initiate_uses_the_trailing_window_without_dates(monkeypatch: pytest.MonkeyPatch, queued: _Queued) -> None:
    _flex(monkeypatch, _FlexClient())
    _call(jobs.handle_trades_flexquery_initiate_request, SimpleNamespace(id=1, payload={"token_id": 3}))
    start, end = _trailing(7)
    assert queued.payloads == [{"token_id": 3, "reference_code": "1000000001", "start_date": start, "end_date": end, "checks": 0}]


def test_flex_initiate_needs_a_token(monkeypatch: pytest.MonkeyPatch, queued: _Queued) -> None:
    client = _FlexClient()
    _flex(monkeypatch, client)
    with pytest.raises(REJECTED):
        _call(jobs.handle_trades_flexquery_initiate_request, SimpleNamespace(id=1, payload={}))
    assert client.sent == []
    assert queued.jobs == []


@pytest.mark.parametrize("missing", ["token_id", "reference_code"])
def test_flex_fetch_needs_a_token_and_reference(monkeypatch: pytest.MonkeyPatch, missing: str) -> None:
    loaded = _flex(monkeypatch, _FlexClient())
    payload = {k: v for k, v in {"token_id": 3, "reference_code": "1000000001"}.items() if k != missing}
    with pytest.raises(REJECTED):
        _call(jobs.handle_trades_flexquery_fetch_report, SimpleNamespace(id=1, payload=payload))
    assert loaded == []


def test_flex_fetch_counts_checks_on_the_payload(monkeypatch: pytest.MonkeyPatch) -> None:
    _flex(monkeypatch, _FlexClient(statement_error=FlexClientError("statement generation in progress")))
    payload = {"token_id": 3, "reference_code": "1000000001", "start_date": "2026-06-01", "end_date": "2026-06-30", "account_code": "U1234567"}
    job = SimpleNamespace(id=1, job_type=JOB_TYPE_TRADES_FLEXQUERY_FETCH_REPORT, payload=payload)

    with pytest.raises(JobDeferred):
        _call(jobs.handle_trades_flexquery_fetch_report, job)
    assert job.payload == {**payload, "checks": 1}

    with pytest.raises(JobDeferred):
        _call(jobs.handle_trades_flexquery_fetch_report, job)
    assert job.payload == {**payload, "checks": 2}


def test_flex_child_job_types(monkeypatch: pytest.MonkeyPatch, queued: _Queued) -> None:
    monkeypatch.setattr(jobs, "load_active_credentials", lambda engine: [_credential()])
    _call(jobs.handle_positions_sync_flexquery, SimpleNamespace(id=1, payload={}))
    assert [job["job_type"] for job in queued.jobs] == [JOB_TYPE_POSITIONS_FLEXQUERY_INITIATE_REQUEST]
    assert queued.jobs[0]["source"] == "job:1"
