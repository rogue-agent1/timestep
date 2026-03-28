#!/usr/bin/env python3
"""timestep — Unix/ISO timestamp converter and time math.

Convert between Unix timestamps, ISO 8601, and human-readable dates.
Calculate time differences and do date arithmetic.

Usage:
    timestep.py now
    timestep.py to-unix "2026-03-28T12:00:00Z"
    timestep.py from-unix 1743163200
    timestep.py diff "2026-01-01" "2026-12-31"
    timestep.py add "2026-03-28" 30d
    timestep.py add "2026-03-28T10:00:00" 2h30m
"""

import re
import sys
import time
import json
import argparse
from datetime import datetime, timezone, timedelta


def parse_datetime(s: str) -> datetime:
    """Parse various datetime formats."""
    s = s.strip()
    
    # Unix timestamp (int or float)
    try:
        ts = float(s)
        if ts > 1e12:  # milliseconds
            ts /= 1000
        return datetime.fromtimestamp(ts, tz=timezone.utc)
    except ValueError:
        pass
    
    formats = [
        '%Y-%m-%dT%H:%M:%S%z',
        '%Y-%m-%dT%H:%M:%SZ',
        '%Y-%m-%dT%H:%M:%S',
        '%Y-%m-%d %H:%M:%S%z',
        '%Y-%m-%d %H:%M:%S',
        '%Y-%m-%d %H:%M',
        '%Y-%m-%d',
        '%m/%d/%Y %H:%M:%S',
        '%m/%d/%Y',
        '%d-%b-%Y',
        '%b %d, %Y',
    ]
    
    for fmt in formats:
        try:
            dt = datetime.strptime(s, fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except ValueError:
            continue
    
    raise ValueError(f'Cannot parse datetime: {s!r}')


DURATION_RE = re.compile(r'(\d+)\s*(s|sec|m|min|h|hr|d|day|w|week|mo|month|y|year)s?', re.I)


def parse_duration(s: str) -> timedelta:
    """Parse human duration like '2h30m', '7d', '1w2d'."""
    matches = DURATION_RE.findall(s)
    if not matches:
        raise ValueError(f'Cannot parse duration: {s!r}')
    
    total = timedelta()
    for val, unit in matches:
        val = int(val)
        u = unit.lower()
        if u in ('s', 'sec'):
            total += timedelta(seconds=val)
        elif u in ('m', 'min'):
            total += timedelta(minutes=val)
        elif u in ('h', 'hr'):
            total += timedelta(hours=val)
        elif u in ('d', 'day'):
            total += timedelta(days=val)
        elif u in ('w', 'week'):
            total += timedelta(weeks=val)
        elif u in ('mo', 'month'):
            total += timedelta(days=val * 30)
        elif u in ('y', 'year'):
            total += timedelta(days=val * 365)
    return total


def format_full(dt: datetime) -> dict:
    unix = dt.timestamp()
    return {
        'iso': dt.isoformat(),
        'unix': int(unix),
        'unix_ms': int(unix * 1000),
        'human': dt.strftime('%A, %B %d, %Y %H:%M:%S %Z'),
        'date': dt.strftime('%Y-%m-%d'),
        'time': dt.strftime('%H:%M:%S'),
        'day_of_week': dt.strftime('%A'),
        'day_of_year': dt.timetuple().tm_yday,
        'week': dt.isocalendar()[1],
    }


def format_duration(td: timedelta) -> str:
    total_seconds = int(td.total_seconds())
    neg = total_seconds < 0
    total_seconds = abs(total_seconds)
    
    days = total_seconds // 86400
    hours = (total_seconds % 86400) // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    
    parts = []
    if days > 0:
        years = days // 365
        remaining_days = days % 365
        months = remaining_days // 30
        remaining_days = remaining_days % 30
        if years > 0:
            parts.append(f'{years}y')
        if months > 0:
            parts.append(f'{months}mo')
        if remaining_days > 0:
            parts.append(f'{remaining_days}d')
    if hours > 0:
        parts.append(f'{hours}h')
    if minutes > 0:
        parts.append(f'{minutes}m')
    if seconds > 0 or not parts:
        parts.append(f'{seconds}s')
    
    result = ' '.join(parts)
    return f'-{result}' if neg else result


def cmd_now(args):
    dt = datetime.now(timezone.utc)
    info = format_full(dt)
    if args.json:
        print(json.dumps(info, indent=2))
    else:
        for k, v in info.items():
            print(f'{k}: {v}')


def cmd_to_unix(args):
    dt = parse_datetime(args.datetime)
    print(int(dt.timestamp()))


def cmd_from_unix(args):
    ts = float(args.timestamp)
    if ts > 1e12:
        ts /= 1000
    dt = datetime.fromtimestamp(ts, tz=timezone.utc)
    info = format_full(dt)
    if args.json:
        print(json.dumps(info, indent=2))
    else:
        for k, v in info.items():
            print(f'{k}: {v}')


def cmd_diff(args):
    a = parse_datetime(args.a)
    b = parse_datetime(args.b)
    delta = b - a
    
    print(f'From: {a.isoformat()}')
    print(f'To:   {b.isoformat()}')
    print(f'Diff: {format_duration(delta)}')
    print(f'Days: {delta.days}')
    print(f'Seconds: {int(delta.total_seconds())}')
    print(f'Hours: {delta.total_seconds() / 3600:.1f}')


def cmd_add(args):
    dt = parse_datetime(args.datetime)
    dur = parse_duration(args.duration)
    result = dt + dur
    info = format_full(result)
    if args.json:
        print(json.dumps(info, indent=2))
    else:
        print(f'Start:    {dt.isoformat()}')
        print(f'Duration: {format_duration(dur)}')
        print(f'Result:   {result.isoformat()}')
        print(f'Human:    {info["human"]}')


def main():
    p = argparse.ArgumentParser(description='Timestamp converter and time math')
    p.add_argument('--json', action='store_true')
    sub = p.add_subparsers(dest='cmd', required=True)

    sub.add_parser('now', help='Show current time in all formats').set_defaults(func=cmd_now)

    st = sub.add_parser('to-unix', help='Convert datetime to Unix timestamp')
    st.add_argument('datetime')
    st.set_defaults(func=cmd_to_unix)

    sf = sub.add_parser('from-unix', help='Convert Unix timestamp to datetime')
    sf.add_argument('timestamp')
    sf.set_defaults(func=cmd_from_unix)

    sd = sub.add_parser('diff', help='Calculate difference between two dates')
    sd.add_argument('a')
    sd.add_argument('b')
    sd.set_defaults(func=cmd_diff)

    sa = sub.add_parser('add', help='Add duration to a date')
    sa.add_argument('datetime')
    sa.add_argument('duration')
    sa.set_defaults(func=cmd_add)

    args = p.parse_args()
    args.func(args)


if __name__ == '__main__':
    main()
