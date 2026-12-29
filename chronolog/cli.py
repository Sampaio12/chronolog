from __future__ import annotations
import argparse, json, sys
from datetime import datetime, timezone, timedelta
from . import __version__
from .errors import ChronoError
from .service import Tracker
from .stats import fmt_duration
from . import exporters

def _parser():
    p = argparse.ArgumentParser(prog="chronolog", description="ChronoLog — local time tracker for freelancers and small teams (no account, no cloud).")
    p.add_argument("--db", default="chronolog.json", help="data file (default: chronolog.json)")
    p.add_argument("--version", action="version", version=f"chronolog {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("project"); sps = sp.add_subparsers(dest="pcmd", required=True)
    a = sps.add_parser("add"); a.add_argument("name"); a.add_argument("--rate", default="0"); a.add_argument("--color", default="")
    sps.add_parser("list")
    a = sps.add_parser("rate"); a.add_argument("name"); a.add_argument("rate")
    a = sps.add_parser("archive"); a.add_argument("name")
    a = sps.add_parser("unarchive"); a.add_argument("name")
    a = sps.add_parser("delete"); a.add_argument("name")
    a = sub.add_parser("start"); a.add_argument("project"); a.add_argument("task"); a.add_argument("--tags", default=""); a.add_argument("--note", default=""); a.add_argument("--no-billable", action="store_true")
    sub.add_parser("stop"); sub.add_parser("status")
    a = sub.add_parser("add"); a.add_argument("project"); a.add_argument("task"); a.add_argument("--start", required=True); a.add_argument("--end", required=True); a.add_argument("--tags", default=""); a.add_argument("--note", default=""); a.add_argument("--no-billable", action="store_true")
    a = sub.add_parser("list"); a.add_argument("--project"); a.add_argument("--tag"); a.add_argument("--since"); a.add_argument("--until")
    a = sub.add_parser("edit"); a.add_argument("id", type=int); a.add_argument("--task"); a.add_argument("--note"); a.add_argument("--tags")
    a = sub.add_parser("delete"); a.add_argument("id", type=int)
    sub.add_parser("stats")
    a = sub.add_parser("export"); a.add_argument("format", choices=["csv","json","md","html"])
    a = sub.add_parser("import"); a.add_argument("file")
    sub.add_parser("demo")
    return p

def _tags(s): return [t for t in (s or "").split(",") if t.strip()]

def run(argv=None, out=None):
    out = out or sys.stdout; args = _parser().parse_args(argv); t = Tracker(args.db)
    try:
        if args.cmd == "project":
            if args.pcmd == "add": p = t.add_project(args.name, args.rate, args.color); print(f"project created: {p.name} (rate {p.rate}/h)", file=out)
            elif args.pcmd == "list":
                ps = t.list_projects(include_archived=True)
                print("no projects yet" if not ps else "\n".join(f"{p.name}  rate={p.rate}/h{'  [archived]' if p.archived else ''}" for p in ps), file=out)
            elif args.pcmd == "rate": p = t.set_rate(args.name, args.rate); print(f"rate updated: {p.name} = {p.rate}/h", file=out)
            elif args.pcmd == "archive": t.archive_project(args.name); print(f"archived: {args.name}", file=out)
            elif args.pcmd == "unarchive": t.archive_project(args.name, False); print(f"unarchived: {args.name}", file=out)
            elif args.pcmd == "delete": t.delete_project(args.name); print(f"deleted: {args.name}", file=out)
        elif args.cmd == "start":
            e = t.start(args.project, args.task, tags=_tags(args.tags), billable=not args.no_billable, note=args.note)
            print(f"started #{e.id}: [{e.project}] {e.task}", file=out)
        elif args.cmd == "stop":
            e = t.stop(); print(f"stopped #{e.id}: {fmt_duration(e.duration_seconds())}", file=out)
        elif args.cmd == "status":
            e = t.running_entry()
            print("no timer running" if not e else f"running #{e.id}: [{e.project}] {e.task} — {fmt_duration(e.duration_seconds())}", file=out)
        elif args.cmd == "add":
            e = t.add_manual(args.project, args.task, args.start, args.end, tags=_tags(args.tags), billable=not args.no_billable, note=args.note)
            print(f"added #{e.id}: {fmt_duration(e.duration_seconds())}", file=out)
        elif args.cmd == "list":
            es = t.list_entries(project=args.project, tag=args.tag, since=args.since, until=args.until)
            print("no entries" if not es else "\n".join(f"#{e.id} [{e.project}] {e.task} — {fmt_duration(e.duration_seconds()) if e.end else 'running'}" for e in es), file=out)
        elif args.cmd == "edit":
            e = t.edit_entry(args.id, task=args.task, note=args.note, tags=_tags(args.tags) if args.tags is not None else None)
            print(f"updated #{e.id}", file=out)
        elif args.cmd == "delete": t.delete_entry(args.id); print(f"deleted entry #{args.id}", file=out)
        elif args.cmd == "stats":
            s = t.summary()
            print(f"total: {fmt_duration(s['total_seconds'])}  billable: {fmt_duration(s['billable_seconds'])}  earnings: {s['earnings']}  entries: {s['entries']}", file=out)
            for n, v in s["by_project"].items(): print(f"  {n}: {fmt_duration(v['seconds'])} ({v['entries']} entries, {v['earnings']})", file=out)
        elif args.cmd == "export":
            es = t.list_entries()
            print({"csv": lambda: exporters.to_csv(es), "json": lambda: exporters.to_json(t),
                   "md": lambda: exporters.to_markdown(t.summary(), es), "html": lambda: exporters.to_html(t.summary(), es)}[args.format](), file=out, end="")
        elif args.cmd == "import":
            payload = json.loads(open(args.file, encoding="utf-8").read())
            np_, ne = t.import_data(payload); print(f"imported: {np_} projects, {ne} entries", file=out)
        elif args.cmd == "demo":
            base = datetime(2026, 12, 29, 9, 0, tzinfo=timezone.utc)
            t.add_project("Website Redesign", "60"); t.add_project("Support", "40")
            t.add_manual("Website Redesign", "Homepage layout", base, base + timedelta(hours=2, minutes=30), tags=["design"])
            t.add_manual("Website Redesign", "Fix checkout bug", base + timedelta(hours=3), base + timedelta(hours=4, minutes=15), tags=["bugfix"])
            t.add_manual("Support", "Client onboarding call", base + timedelta(days=1), base + timedelta(days=1, hours=1), billable=False)
            s = t.summary()
            print(f"demo: total {fmt_duration(s['total_seconds'])}, billable {fmt_duration(s['billable_seconds'])}, earnings {s['earnings']}", file=out)
        return 0
    except ChronoError as e:
        print(f"error: {e}", file=sys.stderr); return 1
    except (OSError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr); return 2

def main(): sys.exit(run())
if __name__ == "__main__": main()
