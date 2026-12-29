from __future__ import annotations
import csv, html, io, json
from .models import fmt_dt
from .stats import fmt_duration

def _guard(v):
    s = "" if v is None else str(v)
    return "'" + s if s[:1] in ("=", "+", "-", "@", "|", "%") else s

def to_csv(entries):
    buf = io.StringIO(); wr = csv.writer(buf)
    wr.writerow(["id","project","task","start","end","duration","billable","tags","note"])
    for e in entries:
        wr.writerow([e.id, _guard(e.project), _guard(e.task), fmt_dt(e.start), fmt_dt(e.end) if e.end else "",
                     fmt_duration(e.duration_seconds()) if e.end else "", "yes" if e.billable else "no",
                     _guard(";".join(e.tags)), _guard(e.note)])
    return buf.getvalue()

def to_json(tracker):
    data = tracker.store.load()
    return json.dumps({"version": 1, "projects": data["projects"], "entries": data["entries"]}, ensure_ascii=False, indent=2) + "\n"

def to_markdown(summary, entries):
    lines = ["# ChronoLog report", "", f"- Total tracked: **{fmt_duration(summary['total_seconds'])}**",
             f"- Billable: **{fmt_duration(summary['billable_seconds'])}**", f"- Earnings: **{summary['earnings']}**",
             f"- Entries: **{summary['entries']}**", "", "## By project", "", "| Project | Time | Entries | Earnings |", "|---|---|---|---|"]
    for name, v in summary["by_project"].items():
        lines.append(f"| {name} | {fmt_duration(v['seconds'])} | {v['entries']} | {v['earnings']} |")
    lines += ["", "## Entries", ""]
    for e in entries:
        dur = fmt_duration(e.duration_seconds()) if e.end else "running"
        lines.append(f"- #{e.id} [{e.project}] {e.task} — {dur} ({fmt_dt(e.start)})")
    return "\n".join(lines) + "\n"

def to_html(summary, entries):
    rows = "".join(f"<tr><td>{e.id}</td><td>{html.escape(e.project)}</td><td>{html.escape(e.task)}</td>"
                   f"<td>{html.escape(fmt_dt(e.start))}</td><td>{html.escape(fmt_duration(e.duration_seconds()) if e.end else 'running')}</td></tr>" for e in entries)
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><title>ChronoLog report</title></head><body>"
            f"<h1>ChronoLog report</h1><p>Total: {html.escape(fmt_duration(summary['total_seconds']))} · "
            f"Earnings: {html.escape(str(summary['earnings']))} · Entries: {summary['entries']}</p>"
            f"<table border=\"1\"><tr><th>ID</th><th>Project</th><th>Task</th><th>Start</th><th>Duration</th></tr>{rows}</table></body></html>\n")
