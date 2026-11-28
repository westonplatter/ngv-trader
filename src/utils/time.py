"""Clock helpers shared by services, routers, and workers."""

from __future__ import annotations

from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

# The calendar that "today" means for expiry and days-to-expiry math. Chicago is
# the reference trade date across the venues traded here (CME rolls at 17:00 CT),
# and it does not change with the time zone of the machine running the code.
EXCHANGE_TZ = ZoneInfo("America/Chicago")


def now_utc() -> datetime:
    """The current time as an aware UTC ``datetime``."""
    return datetime.now(timezone.utc)


def exchange_today(now: datetime | None = None) -> date:
    """Today's date in ``EXCHANGE_TZ``. Pass ``now`` (an aware datetime) to pin the clock."""
    return (now or now_utc()).astimezone(EXCHANGE_TZ).date()
