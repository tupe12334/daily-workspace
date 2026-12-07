#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.9"
# dependencies = ["holidays>=0.60"]
# ///
"""
work-date-resolver helper script.

Commands:
  candidates <input> <today-YYYY-MM-DD>
      Parse the date input and print the resolved date.

      Explicit inputs ('today', 'yesterday', 'YYYY-MM-DD') print that date.

      Empty / unrecognised input (last-working-day mode) prints the newest
      date before today that is not a Fri/Sat weekend and not an Israeli
      public holiday (python-holidays, country IL).

  format <YYYY-MM-DD>
      Given the final resolved date, print all formatted output variables.
"""
import sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import holidays

_WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
_MONTHS   = ["January", "February", "March", "April", "May", "June",
             "July", "August", "September", "October", "November", "December"]
_TZ = ZoneInfo("Asia/Jerusalem")


def _parse(s: str) -> date:
    y, m, d = s.split("-")
    return date(int(y), int(m), int(d))


def _is_weekend(d: date) -> bool:
    return d.weekday() in (4, 5)  # Friday=4, Saturday=5


def _label(d: date) -> str:
    return f"{_WEEKDAYS[d.weekday()]}, {_MONTHS[d.month - 1]} {d.day}, {d.year}"


def cmd_candidates(inp: str, today_str: str) -> None:
    today = _parse(today_str)
    s = inp.strip().lower()

    if s == "today":
        print(today.isoformat())
        return

    if s == "yesterday":
        print((today - timedelta(days=1)).isoformat())
        return

    if len(s) == 10 and s[4] == "-" and s[7] == "-":
        try:
            _parse(s)          # validate it's a real date
            print(s)
            return
        except ValueError:
            pass

    # last-working-day mode: newest non-weekend, non-holiday date before today
    il = holidays.country_holidays("IL")
    candidate = today - timedelta(days=1)
    while _is_weekend(candidate) or candidate in il:
        candidate -= timedelta(days=1)
    print(candidate.isoformat())


def _offset(d: date) -> str:
    """UTC offset of Israel on that day: +02:00 in winter, +03:00 in summer."""
    o = datetime(d.year, d.month, d.day, 12, tzinfo=_TZ).strftime("%z")
    return f"{o[:3]}:{o[3:]}"


def cmd_format(date_str: str) -> None:
    d = _parse(date_str)
    nd = d + timedelta(days=1)
    print(f"DATE: {d.isoformat()}")
    print(f"DATE_LABEL: {_label(d)}")
    print(f"WEEKDAY: {_WEEKDAYS[d.weekday()]}")
    print(f"DATE_START: {d.isoformat()}T00:00:00{_offset(d)}")
    print(f"DATE_END: {d.isoformat()}T23:59:59{_offset(d)}")
    print(f"NEXT_DATE: {nd.isoformat()}")
    print(f"GMAIL_DATE: {d.strftime('%Y/%m/%d')}")
    print(f"GMAIL_NEXT_DATE: {nd.strftime('%Y/%m/%d')}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    cmd = sys.argv[1]
    if cmd == "candidates":
        cmd_candidates(sys.argv[2] if len(sys.argv) > 2 else "", sys.argv[3])
    elif cmd == "format":
        cmd_format(sys.argv[2])
    else:
        print(f"Unknown command: {cmd}", file=sys.stderr)
        sys.exit(1)
