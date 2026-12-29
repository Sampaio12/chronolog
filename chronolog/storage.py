from __future__ import annotations
import json, os, shutil, tempfile
from pathlib import Path
from .errors import ChronoError

class Store:
    """JSON store: atomic writes (tmp + replace), .bak of last good state, corruption guard."""
    def __init__(self, path):
        self.path = Path(path)
        self._data = None
    def _empty(self): return {"version": 1, "projects": [], "entries": [], "next_id": 1}
    def load(self):
        if self._data is not None: return self._data
        if not self.path.exists():
            self._data = self._empty(); return self._data
        try:
            raw = self.path.read_text(encoding="utf-8")
            data = json.loads(raw)
        except (OSError, json.JSONDecodeError) as e:
            raise ChronoError(f"store is corrupted and was preserved untouched: {self.path} ({e})")
        if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("projects"), list) or not isinstance(data.get("entries"), list):
            raise ChronoError(f"store has an unsupported format and was preserved untouched: {self.path}")
        self._data = data; return data
    def save(self):
        data = self.load()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.path.exists():
            try: shutil.copyfile(self.path, self.path.with_suffix(self.path.suffix + ".bak"))
            except OSError: pass
        fd, tmp = tempfile.mkstemp(dir=str(self.path.parent), suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2); f.write("\n")
            os.replace(tmp, self.path)
        except OSError as e:
            try: os.unlink(tmp)
            except OSError: pass
            raise ChronoError(f"could not write store: {e}")
