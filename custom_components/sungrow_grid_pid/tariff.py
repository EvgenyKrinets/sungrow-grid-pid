"""Local-time night discount evaluation for Sungrow Energy Manager.

By default Sunday–Thursday *starting nights* qualify. A Thursday 23:00
window therefore runs through Friday 07:00; Friday and Saturday
evening starts are excluded. This is independent of sunrise/DST.
"""
from datetime import timedelta, time

DISCOUNT_START_DAYS = frozenset((6, 0, 1, 2, 3))  # Sunday through Thursday


def is_discount_time(local_now, start: time = time(23, 0),
                     end: time = time(7, 0), days=None) -> bool:
    """Evaluate selectable starting weekdays (Monday=0, Sunday=6)."""
    allowed_days = DISCOUNT_START_DAYS if days is None else frozenset(days)
    clock = local_now.time().replace(tzinfo=None)
    if start == end:
        return False
    if start < end:
        return local_now.weekday() in allowed_days and start <= clock < end
    if clock >= start:
        starting_day = local_now.date()
    elif clock < end:
        starting_day = local_now.date() - timedelta(days=1)
    else:
        return False
    return starting_day.weekday() in allowed_days


def schedule_snapshot(manager):
    """Read-only interchange format. ISO weeks start on Monday (1)."""
    return {
        "schema": 1,
        "start": manager.tariff_start.isoformat(),
        "end": manager.tariff_end.isoformat(),
        "iso_weekdays": sorted(day + 1 for day in manager.tariff_days),
        "time_zone": manager.hass.config.time_zone,
        "control_enabled": manager.tariff_enabled,
    }
