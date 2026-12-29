from __future__ import annotations
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from .errors import ChronoError

NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ._-]{0,79}$")

def parse_dt(value, field_name="timestamp"):
    if isinstance(value, datetime):
        dt = value
    elif isinstance(value, str) and value.strip():
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            raise ChronoError(f"invalid {field_name}: {value!r}")
    else:
        raise ChronoError(f"invalid {field_name}: {value!r}")
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)

def fmt_dt(dt):
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")

def parse_money(value, field_name="rate"):
    try:
        d = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ChronoError(f"invalid {field_name}: {value!r}")
    if d.is_nan() or d.is_infinite() or d < 0 or d > Decimal("1000000"):
        raise ChronoError(f"{field_name} out of range: {value!r}")
    return d.quantize(Decimal("0.01"))

def clean_name(value, field_name="name"):
    if not isinstance(value, str) or not NAME_RE.match(value.strip()):
        raise ChronoError(f"invalid {field_name}: {value!r} (1-80 chars, letters/digits/space . _ -)")
    return value.strip()

def clean_text(value, field_name="description", max_len=500):
    if value is None: return ""
    if not isinstance(value, str): raise ChronoError(f"invalid {field_name}")
    v = value.strip()
    if len(v) > max_len: raise ChronoError(f"{field_name} too long (max {max_len})")
    return v

def clean_tags(value):
    if value is None: return []
    if isinstance(value, str): value = [t for t in value.split(",")]
    if not isinstance(value, (list, tuple)): raise ChronoError("tags must be a list")
    out = []
    for t in value:
        s = clean_text(t, "tag", 40).lower()
        if s and s not in out: out.append(s)
    if len(out) > 10: raise ChronoError("too many tags (max 10)")
    return out

@dataclass
class Project:
    name: str
    rate: Decimal = Decimal("0.00")
    color: str = ""
    archived: bool = False
    def __post_init__(self):
        self.name = clean_name(self.name, "project name")
        self.rate = parse_money(self.rate, "hourly rate")
        if self.color and not re.match(r"^#[0-9a-fA-F]{6}$", self.color):
            raise ChronoError(f"invalid color: {self.color!r} (use #RRGGBB)")
    def to_dict(self):
        return {"name": self.name, "rate": str(self.rate), "color": self.color, "archived": self.archived}
    @classmethod
    def from_dict(cls, d):
        if not isinstance(d, dict): raise ChronoError("project must be an object")
        return cls(name=d.get("name",""), rate=d.get("rate","0"), color=d.get("color","") or "", archived=bool(d.get("archived", False)))

@dataclass
class Entry:
    id: int
    project: str
    task: str
    start: datetime
    end: datetime | None = None
    tags: list = field(default_factory=list)
    billable: bool = True
    note: str = ""
    def __post_init__(self):
        self.project = clean_name(self.project, "project name")
        self.task = clean_text(self.task, "task", 200)
        if not self.task: raise ChronoError("task must not be empty")
        self.start = parse_dt(self.start, "start")
        if self.end is not None:
            self.end = parse_dt(self.end, "end")
            if self.end <= self.start: raise ChronoError("end must be after start")
            if (self.end - self.start).total_seconds() > 7*24*3600: raise ChronoError("entry longer than 7 days")
        self.tags = clean_tags(self.tags)
        self.note = clean_text(self.note, "note", 500)
        if not isinstance(self.id, int) or isinstance(self.id, bool) or self.id < 1: raise ChronoError("entry id must be a positive integer")
    @property
    def running(self): return self.end is None
    def duration_seconds(self, now=None):
        end = self.end or (parse_dt(now) if now else datetime.now(timezone.utc))
        return max(0.0, (end - self.start).total_seconds())
    def to_dict(self):
        return {"id": self.id, "project": self.project, "task": self.task, "start": fmt_dt(self.start),
                "end": fmt_dt(self.end) if self.end else None, "tags": list(self.tags),
                "billable": self.billable, "note": self.note}
    @classmethod
    def from_dict(cls, d):
        if not isinstance(d, dict): raise ChronoError("entry must be an object")
        return cls(id=d.get("id"), project=d.get("project",""), task=d.get("task",""),
                   start=d.get("start"), end=d.get("end"), tags=d.get("tags") or [],
                   billable=bool(d.get("billable", True)), note=d.get("note","") or "")
