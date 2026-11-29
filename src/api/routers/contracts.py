"""Contracts API router.

Resolves a symbol to contracts from the local ``contracts`` table. A miss queues one
``contracts.sync`` job instead of calling the broker; repeat the lookup once that job
has completed. The API process never opens a TWS connection.
"""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from src.api.deps import get_db
from src.services.cl_contracts import DEFAULT_CL_MIN_DAYS_TO_EXPIRY, normalize_contract_month_input
from src.services.contract_lookup import find_contracts_with_fallback
from src.utils.env_vars import get_int_env

router = APIRouter()
DB_SESSION_DEPENDENCY = Depends(get_db)

SecType = Literal["FUT", "OPT", "FOP", "STK"]
Right = Literal["C", "P"]


class ContractResponse(BaseModel):
    con_id: int
    symbol: str
    sec_type: str
    exchange: str | None
    currency: str | None
    local_symbol: str | None
    trading_class: str | None
    contract_month: str | None
    contract_expiry: str | None
    multiplier: str | None
    strike: float | None
    right: str | None
    days_to_expiry: int | None


class ContractLookupResponse(BaseModel):
    symbol: str
    sec_type: str
    contracts: list[ContractResponse]
    # Set only when nothing matched and a contracts.sync job was queued to fetch the symbol.
    pending_job_id: int | None = None
    message: str | None = None


@router.get("/contracts/lookup", response_model=ContractLookupResponse)
def lookup_contracts(  # noqa: PLR0913 — query params mirror the lookup filters
    symbol: str = Query(min_length=1, description="Ticker symbol, e.g. CL, ES, AAPL"),
    sec_type: SecType = Query(),
    contract_month: str | None = Query(None, description="YYYY-MM, YYYYMM, or a month name like 'March 2026'"),
    contract_expiry: str | None = Query(None, description="Exact expiry, YYYY-MM-DD or YYYYMMDD; takes precedence over contract_month"),
    strike: float | None = Query(None),
    right: Right | None = Query(None),
    min_days_to_expiry: int | None = Query(None, ge=0, description="Defaults to BROKER_CL_MIN_DAYS_TO_EXPIRY"),
    db: Session = DB_SESSION_DEPENDENCY,
) -> ContractLookupResponse:
    """Active contracts for a symbol, soonest expiry first, or the sync job queued to fetch them."""
    try:
        month = normalize_contract_month_input(contract_month)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    normalized_symbol = symbol.strip().upper()
    if min_days_to_expiry is None:
        min_days_to_expiry = get_int_env("BROKER_CL_MIN_DAYS_TO_EXPIRY", DEFAULT_CL_MIN_DAYS_TO_EXPIRY)

    lookup = find_contracts_with_fallback(
        session=db,
        symbol=normalized_symbol,
        sec_type=sec_type,
        contract_month=month,
        min_days_to_expiry=min_days_to_expiry,
        strike=strike,
        right=right,
        contract_expiry=contract_expiry,
    )
    if lookup.pending_job_id is not None:
        # The worker only sees the queued job once it is committed.
        db.commit()

    return ContractLookupResponse(
        symbol=normalized_symbol,
        sec_type=sec_type,
        contracts=[ContractResponse(**contract) for contract in lookup.contracts],
        pending_job_id=lookup.pending_job_id,
        message=lookup.message,
    )
