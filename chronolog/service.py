from __future__ import annotations
from datetime import datetime, timezone, timedelta
from .errors import ChronoError
from .models import Project, Entry, parse_dt
from .storage import Store
from . import stats as stats_mod

def _now(): return datetime.now(timezone.utc)

class Tracker:
    def __init__(self, path, clock=None):
        self.store = Store(path); self.clock = clock or _now
    # projects
    def add_project(self, name, rate="0", color=""):
        data = self.store.load()
        p = Project(name=name, rate=rate, color=color or "")
        if any(x["name"].lower() == p.name.lower() for x in data["projects"]): raise ChronoError(f"project already exists: {p.name}")
        data["projects"].append(p.to_dict()); self.store.save(); return p
    def list_projects(self, include_archived=False):
        return [p for p in (Project.from_dict(x) for x in self.store.load()["projects"]) if include_archived or not p.archived]
    def get_project(self, name):
        for p in self.list_projects(include_archived=True):
            if p.name.lower() == str(name).lower(): return p
        raise ChronoError(f"project not found: {name}")
    def set_rate(self, name, rate):
        p = self.get_project(name); p.rate = Project(name=p.name, rate=rate).rate
        data = self.store.load()
        for x in data["projects"]:
            if x["name"] == p.name: x["rate"] = str(p.rate)
        self.store.save(); return p
    def archive_project(self, name, archived=True):
        p = self.get_project(name); data = self.store.load()
        for x in data["projects"]:
            if x["name"] == p.name: x["archived"] = archived
        self.store.save(); return p
    def delete_project(self, name):
        p = self.get_project(name); data = self.store.load()
        if any(e["project"] == p.name for e in data["entries"]): raise ChronoError("project has entries; archive it instead of deleting")
        data["projects"] = [x for x in data["projects"] if x["name"] != p.name]; self.store.save()
    # entries
    def _entries(self): return [Entry.from_dict(x) for x in self.store.load()["entries"]]
    def list_entries(self, project=None, since=None, until=None, tag=None):
        out = []
        for e in self._entries():
            if project and e.project.lower() != project.lower(): continue
            if tag and tag.lower() not in e.tags: continue
            if since and e.start.date() < parse_dt(since).date(): continue
            if until and e.start.date() > parse_dt(until).date(): continue
            out.append(e)
        return sorted(out, key=lambda e: (e.start, e.id))
    def running_entry(self):
        for e in self._entries():
            if e.running: return e
        return None
    def start(self, project, task, tags=None, billable=True, note="", when=None):
        p = self.get_project(project)
        if p.archived: raise ChronoError(f"project is archived: {p.name}")
        if self.running_entry(): raise ChronoError("a timer is already running; stop it first")
        data = self.store.load()
        e = Entry(id=data["next_id"], project=p.name, task=task, start=when or self.clock(), tags=tags or [], billable=billable, note=note)
        data["entries"].append(e.to_dict()); data["next_id"] += 1; self.store.save(); return e
    def stop(self, when=None):
        e = self.running_entry()
        if not e: raise ChronoError("no timer is running")
        end = when or self.clock()
        if parse_dt(end) <= e.start: raise ChronoError("stop time must be after start")
        data = self.store.load()
        for x in data["entries"]:
            if x["id"] == e.id: x["end"] = Entry(id=e.id, project=e.project, task=e.task, start=e.start, end=end, tags=e.tags, billable=e.billable, note=e.note).to_dict()["end"]
        self.store.save(); return self.get_entry(e.id)
    def add_manual(self, project, task, start, end, tags=None, billable=True, note=""):
        p = self.get_project(project); data = self.store.load()
        e = Entry(id=data["next_id"], project=p.name, task=task, start=start, end=end, tags=tags or [], billable=billable, note=note)
        for other in self._entries():
            if other.end and e.start < other.end and parse_dt(e.end) > other.start: raise ChronoError(f"overlaps entry #{other.id}")
        data["entries"].append(e.to_dict()); data["next_id"] += 1; self.store.save(); return e
    def get_entry(self, entry_id):
        for e in self._entries():
            if e.id == entry_id: return e
        raise ChronoError(f"entry not found: {entry_id}")
    def delete_entry(self, entry_id):
        self.get_entry(entry_id); data = self.store.load()
        data["entries"] = [x for x in data["entries"] if x["id"] != entry_id]; self.store.save()
    def edit_entry(self, entry_id, task=None, note=None, tags=None, billable=None):
        e = self.get_entry(entry_id)
        new = Entry(id=e.id, project=e.project, task=task if task is not None else e.task, start=e.start, end=e.end,
                    tags=tags if tags is not None else e.tags, billable=e.billable if billable is None else billable,
                    note=note if note is not None else e.note)
        data = self.store.load()
        for x in data["entries"]:
            if x["id"] == entry_id: x.update(new.to_dict())
        self.store.save(); return new
    def summary(self, now=None): return stats_mod.summarize(self._entries(), self.list_projects(include_archived=True), now=now or self.clock())
    def import_data(self, payload):
        if not isinstance(payload, dict) or payload.get("version") != 1: raise ChronoError("import file must be a ChronoLog export (version 1)")
        projects = [Project.from_dict(x) for x in payload.get("projects", [])]
        entries = [Entry.from_dict(x) for x in payload.get("entries", [])]
        names = {p.name.lower() for p in projects}
        for e in entries:
            if e.project.lower() not in names: raise ChronoError(f"entry #{e.id} references unknown project {e.project}")
        ids = [e.id for e in entries]
        if len(ids) != len(set(ids)): raise ChronoError("duplicate entry ids in import")
        if sum(1 for e in entries if e.running) > 1: raise ChronoError("import has more than one running entry")
        data = self.store.load(); data["projects"] = [p.to_dict() for p in projects]
        data["entries"] = [e.to_dict() for e in entries]; data["next_id"] = (max(ids) + 1) if ids else 1
        self.store.save(); return len(projects), len(entries)
