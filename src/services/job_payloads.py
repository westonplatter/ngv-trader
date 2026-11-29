"""One Pydantic model per job type: what a job's payload may hold.

``enqueue_job`` validates every payload against its model, so a bad payload is
rejected when the job is queued (``POST /jobs`` answers 400) rather than when the
worker runs it. Handlers call ``Model.parse(job)`` on their first line instead of
reading ``job.payload`` with ``.get``.

Unknown keys are rejected. Types use Pydantic's default lax mode, so ``"5"`` is
accepted as ``5``. Defaults match what the handlers used before the models.
The registry that maps each job type to its model lives in ``src/services/jobs.py``
next to the job type constants.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from src.models import Job
from src.services.trade_sync_flexquery import previous_business_day
from src.services.tws_connection import DEFAULT_CONNECT_TIMEOUT_SECONDS, DEFAULT_HOST, TwsConnection
from src.utils.env_vars import get_int_env

# Stripped, upper-cased, and not blank.
UpperStr = Annotated[str, StringConstraints(strip_whitespace=True, to_upper=True, min_length=1)]


class JobPayload(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    @classmethod
    def parse(cls, job: Job) -> Self:
        return cls.model_validate(job.payload or {})

    def stored(self) -> dict:
        """The payload as JSON to store on a job, leaving out unset optional fields."""
        return self.model_dump(mode="json", exclude_none=True)


# ── TWS jobs ──────────────────────────────────────────────────────────────────


class TwsPayload(JobPayload):
    """Optional connection overrides. Unset fields fall back to env and the handler's defaults."""

    host: str | None = None
    port: int | None = None
    client_id: int | None = None
    connect_timeout_seconds: float | None = None

    def connection(self, *, default_client_id: int, default_timeout: float = DEFAULT_CONNECT_TIMEOUT_SECONDS) -> TwsConnection:
        """The connection to open. The port falls back to `BROKER_TWS_PORT`; there is no built-in default port."""
        port = self.port if self.port is not None else get_int_env("BROKER_TWS_PORT")
        if port is None:
            raise RuntimeError("BROKER_TWS_PORT is not set and no port was provided in job payload.")
        return TwsConnection(
            host=self.host or DEFAULT_HOST,
            port=port,
            client_id=self.client_id if self.client_id is not None else default_client_id,
            connect_timeout_seconds=self.connect_timeout_seconds if self.connect_timeout_seconds is not None else default_timeout,
        )


class ContractSpecPayload(JobPayload):
    """One ``contracts.sync`` spec."""

    sec_type: str = "FUT"
    symbol: str = "CL"
    exchange: str = Field(min_length=1)
    currency: str = "USD"


class ContractsSync(TwsPayload):
    """An empty list syncs the CL future."""

    specs: list[ContractSpecPayload] = Field(default_factory=list)


class ContractsChainSync(TwsPayload):
    symbol: str = "CL"
    # Resolved from the symbol when unset.
    exchange: str | None = None
    currency: str = "USD"
    front_n: int = 6


class ContractsQualifyAndSnapshot(TwsPayload):
    """Either ``con_ids``, or a full option spec."""

    con_ids: list[int] | None = None
    symbol: str | None = None
    sec_type: str = "FOP"
    exchange: str | None = None
    trading_class: str = ""
    expiration: str | None = None
    strike: float | None = None
    right: str | None = None
    currency: str = "USD"

    @model_validator(mode="after")
    def _con_ids_or_full_spec(self) -> Self:
        if not self.con_ids and not all([self.symbol, self.exchange, self.expiration, self.strike, self.right]):
            raise ValueError("Missing required fields: symbol, exchange, expiration, strike, right")
        return self


class ContractsSyncActivated(TwsPayload):
    """``None`` syncs every activated product."""

    symbols: list[str] | None = None


class WatchlistAddInstrument(TwsPayload):
    watch_list_id: int
    symbol: UpperStr
    sec_type: UpperStr
    exchange: UpperStr
    contract_month: str | None = None
    strike: float | None = None
    right: str | None = None


class WatchlistQuotesRefresh(TwsPayload):
    watch_list_id: int


class MarketDataFuturesPrices(TwsPayload):
    symbol: str = "CL"
    front_n: int = 6


class MarketDataFuturesOptions(TwsPayload):
    symbol: str = "CL"
    underlying_con_id: int | None = None
    strike_gte: float | None = None
    strike_lte: float | None = None
    dte_lte: int | None = None
    right: str | None = None
    modulus_eq: float | None = None
    front_n: int = 6


class MarketDataSnapshot(TwsPayload):
    con_ids: list[int] = Field(default_factory=list)


class TradesSyncTws(TwsPayload):
    lookback_days: int = 7


class TwsOverlaySync(TwsPayload):
    """``intraday.sync.tws`` and ``option_metrics.sync.tws``."""

    # The positions API sends it; the sync covers every account and ignores it.
    account_code: str | None = None


# ── FlexQuery jobs ────────────────────────────────────────────────────────────


class FlexWindow(JobPayload):
    """An explicit window, or a trailing span of ``days`` ending on the previous business day."""

    account_code: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    days: int | None = None

    def window(self, default_days: int = 7) -> tuple[date, date]:
        """The explicit window when both dates are set, else ``days`` (or ``default_days``) ending on the previous business day.

        ``default_days=0`` yields that single day, which is what an end-of-day
        position snapshot wants.
        """
        if self.start_date is not None and self.end_date is not None:
            return self.start_date, self.end_date
        end_date = previous_business_day()
        return end_date - timedelta(days=self.days if self.days is not None else default_days), end_date


class FlexFanOut(FlexWindow):
    """``*.sync.flexquery``: queue one ``initiate_request`` per active token, or only ``token_id``."""

    token_id: int | None = None


class FlexInitiateRequest(FlexWindow):
    token_id: int


class FlexFetchReport(FlexWindow):
    token_id: int
    reference_code: str = Field(min_length=1)
    checks: int = 0
