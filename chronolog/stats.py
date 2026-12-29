from __future__ import annotations
from collections import defaultdict
from datetime import timedelta
from decimal import Decimal

def summarize(entries, projects, now=None):
    rates = {p.name: p.rate for p in projects}
    by_project = defaultdict(lambda: {"seconds": 0.0, "entries": 0, "earnings": Decimal("0.00")})
    by_day = defaultdict(float); total = 0.0; billable = 0.0; earnings = Decimal("0.00"); running = 0
    for e in entries:
        s = e.duration_seconds(now); total += s
        by_day[e.start.date().isoformat()] += s
        bp = by_project[e.project]; bp["seconds"] += s; bp["entries"] += 1
        if e.running: running += 1
        if e.billable:
            billable += s
            earn = (Decimal(str(s)) / Decimal(3600) * rates.get(e.project, Decimal("0"))).quantize(Decimal("0.01"))
            bp["earnings"] += earn; earnings += earn
    return {"total_seconds": total, "billable_seconds": billable, "earnings": earnings,
            "entries": len(entries), "running": running,
            "by_project": {k: by_project[k] for k in sorted(by_project)},
            "by_day": {k: by_day[k] for k in sorted(by_day)}}

def fmt_duration(seconds):
    s = int(round(seconds)); h, rem = divmod(s, 3600); m, sec = divmod(rem, 60)
    return f"{h}h {m:02d}m" if sec == 0 else f"{h}h {m:02d}m {sec:02d}s"

def week_window(day):
    start = day - timedelta(days=day.weekday()); return start, start + timedelta(days=6)
