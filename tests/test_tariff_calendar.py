"""Coverage shared with the Solar Yield Forecast minute and weekday contract."""
import unittest
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from test_restart_restore import FakeHass, FakeEntry, manager_module
from sungrow_grid_pid.tariff import is_discount_time


class CalendarTests(unittest.TestCase):
    def test_weekday_masks_and_boundaries(self):
        for mask in range(128):
            days = {i for i in range(7) if mask & (1 << i)}
            for start,end in [(1397,463),(557,1023),(0,0),(0,90),(1397,0),(412,419)]:
                for wd in range(7):
                    day = datetime(2026,12,28)+timedelta(days=wd)
                    for m in {0,1439,start,end,(start-1)%1440,(end-1)%1440}:
                        value=is_discount_time(day+timedelta(minutes=m),
                            time(*divmod(start,60)),time(*divmod(end,60)),days)
                        expected=(wd-(m<start))%7 in days and (m-start)%1440 < (end-start)%1440
                        self.assertEqual(value,expected)

    def test_jerusalem_year_month_and_clock_transitions(self):
        tz=ZoneInfo("Asia/Jerusalem")
        for m,d,h in [(1,1,7),(2,1,8),(3,26,6),(10,31,1)]:
            start=datetime(2027,m,d,tzinfo=tz)
            stop=start+timedelta(days=1)
            instants=[datetime.fromtimestamp(t,tz) for t in range(int(start.timestamp()),int(stop.timestamp()),60)]
            self.assertEqual(sum(map(is_discount_time,instants)),60*h)
            if m==10:
                self.assertEqual(sum(is_discount_time(x,time(1,30),time(2)) for x in instants),60)
            if m==3:
                self.assertEqual(sum(is_discount_time(x,time(2,30),time(4),{4}) for x in instants),60)


class SnapshotTests(unittest.IsolatedAsyncioTestCase):
    async def test_snapshot_read_has_no_side_effects_and_restores_empty_days(self):
        hass=FakeHass({"tariff_days":[],"tariff_enabled":False})
        manager,_=await manager_module.setup_manager(hass,FakeEntry())
        self.assertEqual(manager.tariff_snapshot()["iso_weekdays"],[])
        manager.tariff_start=time(23,17)
        manager.tariff_end=time(7,43)
        manager.tariff_days={6,3}
        snap=manager.tariff_snapshot()
        self.assertEqual(snap,dict(schema=1,iso_weekdays=[4,7],start="23:17:00",
            end="07:43:00",time_zone="UTC",control_enabled=False))
        snap["iso_weekdays"].clear()
        self.assertEqual(manager.tariff_days,{6,3})
        self.assertEqual(hass.services.calls,[])
