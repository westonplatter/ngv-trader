"""Connection settings for TWS / IB Gateway, and the one place that opens an `IB` session.

Services take a connected `IB` and never connect on their own. Callers build a
`TwsConnection` (the worker from a job payload, scripts from env), then either
borrow a pooled session from `IBSessionPool` or open a short-lived one with
`connect_ib`.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any

from ib_async import IB

from src.utils.env_vars import get_int_env

DEFAULT_HOST = "127.0.0.1"
DEFAULT_CONNECT_TIMEOUT_SECONDS = 20.0


@dataclass(frozen=True)
class TwsConnection:
    host: str
    port: int
    client_id: int
    connect_timeout_seconds: float = DEFAULT_CONNECT_TIMEOUT_SECONDS

    @classmethod
    def from_payload(
        cls,
        payload: dict[str, Any],
        *,
        default_client_id: int,
        default_timeout: float = DEFAULT_CONNECT_TIMEOUT_SECONDS,
    ) -> TwsConnection:
        """Read host, port, client_id and timeout from a job payload, falling back to env and the given defaults.

        The port falls back to `BROKER_TWS_PORT`; there is no built-in default port.
        """
        port_raw = payload.get("port")
        port = port_raw if isinstance(port_raw, int) else get_int_env("BROKER_TWS_PORT")
        if port is None:
            raise RuntimeError("BROKER_TWS_PORT is not set and no port was provided in job payload.")

        client_id_raw = payload.get("client_id")
        timeout_raw = payload.get("connect_timeout_seconds")
        return cls(
            host=str(payload.get("host") or DEFAULT_HOST),
            port=port,
            client_id=client_id_raw if isinstance(client_id_raw, int) else default_client_id,
            connect_timeout_seconds=float(timeout_raw) if isinstance(timeout_raw, (int, float)) else default_timeout,
        )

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
