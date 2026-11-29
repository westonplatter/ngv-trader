"""TwsConnection payload parsing, and the shared connect helpers' timeout and cleanup behavior."""

from __future__ import annotations

from typing import Any

import pytest

from src.services import tws_connection
from src.services.job_payloads import TwsPayload
from src.services.tws_connection import TwsConnection, connect_ib
from src.workers.jobs import IBSessionPool


class _FakeIB:
    instances: list[_FakeIB] = []
    connect_error: Exception | None = None

    def __init__(self) -> None:
        self.connected = False
        self.connect_args: tuple[Any, ...] = ()
        _FakeIB.instances.append(self)

    def connect(self, host: str, port: int, *, clientId: int, timeout: float) -> None:  # noqa: N803 — mirrors ib_async
        self.connect_args = (host, port, clientId, timeout)
        if _FakeIB.connect_error is not None:
            raise _FakeIB.connect_error
        self.connected = True

    def isConnected(self) -> bool:  # noqa: N802 — mirrors ib_async
        return self.connected

    def disconnect(self) -> None:
        self.connected = False


@pytest.fixture
def fake_ib(monkeypatch: pytest.MonkeyPatch) -> type[_FakeIB]:
    _FakeIB.instances = []
    _FakeIB.connect_error = None
    monkeypatch.setattr(tws_connection, "IB", _FakeIB)
    return _FakeIB


CONN = TwsConnection(host="10.0.0.5", port=4001, client_id=9, connect_timeout_seconds=3.0)


def test_payload_connection_prefers_payload_values(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BROKER_TWS_PORT", "4002")
    payload = TwsPayload(host="10.0.0.5", port=4001, client_id=9, connect_timeout_seconds=3)

    assert payload.connection(default_client_id=31) == CONN


def test_payload_connection_falls_back_to_env_and_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BROKER_TWS_PORT", "4002")

    assert TwsPayload().connection(default_client_id=31) == TwsConnection("127.0.0.1", 4002, 31, 20.0)
    assert TwsPayload().connection(default_client_id=141, default_timeout=10.0).connect_timeout_seconds == 10.0


def test_payload_connection_requires_a_port(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("BROKER_TWS_PORT", raising=False)

    with pytest.raises(RuntimeError, match="BROKER_TWS_PORT is not set"):
        TwsPayload().connection(default_client_id=31)


def test_connect_ib_connects_and_disconnects_on_exit(fake_ib: type[_FakeIB]) -> None:
    with connect_ib(CONN) as ib:
        assert ib.isConnected()
    (created,) = fake_ib.instances
    assert created.connect_args == ("10.0.0.5", 4001, 9, 3.0)
    assert not created.isConnected()


def test_connect_ib_disconnects_when_the_body_raises(fake_ib: type[_FakeIB]) -> None:
    with pytest.raises(ValueError, match="boom"), connect_ib(CONN):
        raise ValueError("boom")
    (created,) = fake_ib.instances
    assert not created.isConnected()


def test_connect_timeout_names_the_connection(fake_ib: type[_FakeIB]) -> None:
    fake_ib.connect_error = TimeoutError()

    with pytest.raises(RuntimeError, match=r"Timed out connecting to TWS/Gateway \(host=10\.0\.0\.5, port=4001, client_id=9, timeout=3\.0s\)"):
        with connect_ib(CONN):
            pass


def test_pool_reuses_a_live_session_and_replaces_a_dropped_one(fake_ib: type[_FakeIB]) -> None:
    pool = IBSessionPool()

    first = pool.get(CONN)
    assert pool.get(CONN) is first

    first.disconnect()
    second = pool.get(CONN)
    assert second is not first
    assert len(fake_ib.instances) == 2
    assert pool.active_count() == 1
