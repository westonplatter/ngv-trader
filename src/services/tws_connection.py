"""Connection settings for TWS / IB Gateway, and the one place that opens an `IB` session.

Services take a connected `IB` and never connect on their own. Callers build a
`TwsConnection` (the worker from a job payload with `TwsPayload.connection()`, scripts
from env), then either
borrow a pooled session from `IBSessionPool` or open a short-lived one with
`connect_ib`.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass

from ib_async import IB

DEFAULT_HOST = "127.0.0.1"
DEFAULT_CONNECT_TIMEOUT_SECONDS = 20.0


@dataclass(frozen=True)
class TwsConnection:
    host: str
    port: int
    client_id: int
    connect_timeout_seconds: float = DEFAULT_CONNECT_TIMEOUT_SECONDS

    def describe(self) -> str:
        return f"host={self.host}, port={self.port}, client_id={self.client_id}, timeout={self.connect_timeout_seconds}s"


def open_ib(conn: TwsConnection) -> IB:
    """Connect a new `IB` session. The caller owns it and must disconnect it."""
    ib = IB()
    try:
        ib.connect(conn.host, conn.port, clientId=conn.client_id, timeout=conn.connect_timeout_seconds)
    except TimeoutError as exc:
        raise RuntimeError(f"Timed out connecting to TWS/Gateway ({conn.describe()}).") from exc
    return ib


@contextmanager
def connect_ib(conn: TwsConnection) -> Iterator[IB]:
    """A short-lived `IB` session that is disconnected on exit, including on error."""
    ib = open_ib(conn)
    try:
        yield ib
    finally:
        if ib.isConnected():
            ib.disconnect()
