"""Exchange-calendar "today": pinned near Chicago midnight, independent of the machine's time zone."""

from __future__ import annotations

from datetime import UTC, date, datetime

import pytest

from src.services.option_expiry import option_expiry_and_dte
from src.services.trade_sync_flexquery import previous_business_day
from src.utils import time as clock
from src.utils.time import exchange_today

# 2026-11-28 is a Saturday. Chicago is on CST (UTC-6), so midnight CT is 06:00 UTC.
BEFORE_CT_MIDNIGHT = datetime(2026, 11, 28, 5, 30, tzinfo=UTC)  # Fri 23:30 CT
AFTER_CT_MIDNIGHT = datetime(2026, 11, 28, 6, 30, tzinfo=UTC)  # Sat 00:30 CT


@pytest.mark.parametrize(
    ("now", "expected"),
    [
        (BEFORE_CT_MIDNIGHT, date(2026, 11, 27)),
        (AFTER_CT_MIDNIGHT, date(2026, 11, 28)),
        # Summer: CDT (UTC-5), so midnight CT is 05:00 UTC.
        (datetime(2026, 7, 1, 4, 30, tzinfo=UTC), date(2026, 6, 30)),
        (datetime(2026, 7, 1, 5, 30, tzinfo=UTC), date(2026, 7, 1)),
    ],
)
def test_exchange_today_follows_the_chicago_calendar(now: datetime, expected: date) -> None:
    assert exchange_today(now) == expected


def test_exchange_today_reads_the_shared_clock(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(clock, "now_utc", lambda: BEFORE_CT_MIDNIGHT)
    assert exchange_today() == date(2026, 11, 27)


def test_dte_counts_from_the_exchange_date_after_utc_midnight(monkeypatch: pytest.MonkeyPatch) -> None:
    # After 00:00 UTC but before 00:00 CT, an option expiring on the UTC date still has one day left.
    monkeypatch.setattr(clock, "now_utc", lambda: BEFORE_CT_MIDNIGHT)
    assert option_expiry_and_dte("OPT", "20261128") == ("2026-11-28", 1)

    monkeypatch.setattr(clock, "now_utc", lambda: AFTER_CT_MIDNIGHT)
    assert option_expiry_and_dte("OPT", "20261128") == ("2026-11-28", 0)


def test_previous_business_day_defaults_to_the_exchange_date(monkeypatch: pytest.MonkeyPatch) -> None:
    # Fri 23:30 CT: the last complete business day is Thursday, not Friday.
    monkeypatch.setattr(clock, "now_utc", lambda: BEFORE_CT_MIDNIGHT)
    assert previous_business_day() == date(2026, 11, 26)

    monkeypatch.setattr(clock, "now_utc", lambda: AFTER_CT_MIDNIGHT)
    assert previous_business_day() == date(2026, 11, 27)
