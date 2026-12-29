
import io, json, tempfile, unittest
from datetime import datetime, timezone, timedelta
from decimal import Decimal
from pathlib import Path
from chronolog.cli import run
from chronolog.errors import ChronoError
from chronolog.models import Project, Entry
from chronolog.service import Tracker
from chronolog.stats import fmt_duration, summarize
from chronolog import exporters

T0 = datetime(2026,12,29,9,0,tzinfo=timezone.utc)
class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(); self.db = str(Path(self.dir)/"db.json")
        self.now = [T0]; self.t = Tracker(self.db, clock=lambda: self.now[0])
        self.t.add_project("Alpha","60"); self.t.add_project("Beta","30")
    def adv(self, **kw): self.now[0] += timedelta(**kw)

class TestProjects(Base):
    def test_add_and_list(self): self.assertEqual([p.name for p in self.t.list_projects()], ["Alpha","Beta"])
    def test_duplicate_case_insensitive(self):
        with self.assertRaises(ChronoError): self.t.add_project("alpha")
    def test_invalid_name(self):
        for bad in ["", " x"*50, "a/b", "!!"]: 
            with self.assertRaises(ChronoError): self.t.add_project(bad)
    def test_invalid_rate(self):
        for bad in ["-1","abc","1e999","NaN"]:
            with self.assertRaises(ChronoError): self.t.add_project("P"+bad[:2]+"x", bad)
    def test_rate_quantized(self): self.assertEqual(self.t.add_project("Gamma","10.006").rate, Decimal("10.01"))
    def test_invalid_color(self):
        with self.assertRaises(ChronoError): self.t.add_project("Gamma","0","red")
    def test_valid_color(self): self.assertEqual(self.t.add_project("Gamma","0","#00ffAA").color, "#00ffAA")
    def test_set_rate(self): self.assertEqual(self.t.set_rate("alpha","75").rate, Decimal("75.00"))
    def test_set_rate_unknown(self):
        with self.assertRaises(ChronoError): self.t.set_rate("Nope","1")
    def test_archive_hides_and_blocks_start(self):
        self.t.archive_project("Beta"); self.assertEqual([p.name for p in self.t.list_projects()], ["Alpha"])
        with self.assertRaises(ChronoError): self.t.start("Beta","x")
    def test_unarchive(self): self.t.archive_project("Beta"); self.t.archive_project("Beta",False); self.assertEqual(len(self.t.list_projects()),2)
    def test_delete_empty_project(self): self.t.add_project("Gamma"); self.t.delete_project("Gamma"); self.assertEqual(len(self.t.list_projects()),2)
    def test_delete_project_with_entries_blocked(self):
        self.t.add_manual("Alpha","x",T0,T0+timedelta(hours=1))
        with self.assertRaises(ChronoError): self.t.delete_project("Alpha")

class TestTimer(Base):
    def test_start_stop_duration(self):
        e=self.t.start("Alpha","Build"); self.adv(hours=1,minutes=30); done=self.t.stop()
        self.assertEqual(done.id,e.id); self.assertEqual(done.duration_seconds(),5400)
    def test_double_start_blocked(self):
        self.t.start("Alpha","a")
        with self.assertRaises(ChronoError): self.t.start("Alpha","b")
    def test_stop_without_running(self):
        with self.assertRaises(ChronoError): self.t.stop()
    def test_stop_before_start_blocked(self):
        self.t.start("Alpha","a")
        with self.assertRaises(ChronoError): self.t.stop(when=T0-timedelta(minutes=1))
    def test_start_unknown_project(self):
        with self.assertRaises(ChronoError): self.t.start("Nope","x")
    def test_empty_task_blocked(self):
        with self.assertRaises(ChronoError): self.t.start("Alpha","  ")
    def test_running_entry_visible(self): self.t.start("Alpha","a"); self.assertIsNotNone(self.t.running_entry())
    def test_status_after_stop_none(self): self.t.start("Alpha","a"); self.adv(hours=1); self.t.stop(); self.assertIsNone(self.t.running_entry())

class TestManual(Base):
    def test_add_manual(self):
        e=self.t.add_manual("Alpha","Docs",T0,T0+timedelta(hours=2)); self.assertEqual(e.duration_seconds(),7200)
    def test_end_before_start(self):
        with self.assertRaises(ChronoError): self.t.add_manual("Alpha","x",T0,T0)
    def test_too_long(self):
        with self.assertRaises(ChronoError): self.t.add_manual("Alpha","x",T0,T0+timedelta(days=8))
    def test_overlap_blocked(self):
        self.t.add_manual("Alpha","x",T0,T0+timedelta(hours=2))
        with self.assertRaises(ChronoError): self.t.add_manual("Beta","y",T0+timedelta(hours=1),T0+timedelta(hours=3))
    def test_adjacent_ok(self):
        self.t.add_manual("Alpha","x",T0,T0+timedelta(hours=1)); self.t.add_manual("Alpha","y",T0+timedelta(hours=1),T0+timedelta(hours=2))
        self.assertEqual(len(self.t.list_entries()),2)
    def test_invalid_date(self):
        with self.assertRaises(ChronoError): self.t.add_manual("Alpha","x","not-a-date",T0)
    def test_tags_normalized(self):
        e=self.t.add_manual("Alpha","x",T0,T0+timedelta(hours=1),tags=["Dev","dev","OPS"]); self.assertEqual(e.tags,["dev","ops"])
    def test_filter_project(self):
        self.t.add_manual("Alpha","x",T0,T0+timedelta(hours=1)); self.t.add_manual("Beta","y",T0+timedelta(hours=2),T0+timedelta(hours=3))
        self.assertEqual(len(self.t.list_entries(project="beta")),1)
    def test_filter_tag(self):
        self.t.add_manual("Alpha","x",T0,T0+timedelta(hours=1),tags=["deep"])
        self.assertEqual(len(self.t.list_entries(tag="DEEP")),1); self.assertEqual(len(self.t.list_entries(tag="no")),0)
    def test_filter_since_until(self):
        self.t.add_manual("Alpha","x",T0,T0+timedelta(hours=1))
        self.assertEqual(len(self.t.list_entries(since="2026-12-30")),0); self.assertEqual(len(self.t.list_entries(until="2026-12-29")),1)
    def test_edit_and_delete(self):
        e=self.t.add_manual("Alpha","x",T0,T0+timedelta(hours=1)); self.t.edit_entry(e.id,task="y",note="n")
        self.assertEqual(self.t.get_entry(e.id).task,"y"); self.t.delete_entry(e.id)
        with self.assertRaises(ChronoError): self.t.get_entry(e.id)
    def test_delete_unknown(self):
        with self.assertRaises(ChronoError): self.t.delete_entry(999)

class TestStats(Base):
    def test_totals_and_earnings(self):
        self.t.add_manual("Alpha","x",T0,T0+timedelta(hours=2))
        self.t.add_manual("Beta","y",T0+timedelta(hours=3),T0+timedelta(hours=4),billable=False)
        s=self.t.summary(); self.assertEqual(s["total_seconds"],10800); self.assertEqual(s["billable_seconds"],7200)
        self.assertEqual(s["earnings"],Decimal("120.00")); self.assertEqual(s["by_project"]["Alpha"]["entries"],1)
    def test_fmt_duration(self):
        self.assertEqual(fmt_duration(0),"0h 00m"); self.assertEqual(fmt_duration(3661),"1h 01m 01s"); self.assertEqual(fmt_duration(7200),"2h 00m")
    def test_by_day(self):
        self.t.add_manual("Alpha","x",T0,T0+timedelta(hours=1)); s=self.t.summary(); self.assertIn("2026-12-29",s["by_day"])

class TestExportImport(Base):
    def setUp(self):
        super().setUp(); self.t.add_manual("Alpha","x <script>",T0,T0+timedelta(hours=1),note="=cmd")
    def test_csv_formula_guard(self):
        out=exporters.to_csv(self.t.list_entries()); self.assertIn("'=cmd",out)
    def test_html_escapes(self):
        out=exporters.to_html(self.t.summary(),self.t.list_entries()); self.assertNotIn("<script>",out); self.assertIn("&lt;script&gt;",out)
    def test_json_roundtrip(self):
        data=json.loads(exporters.to_json(self.t)); t2=Tracker(str(Path(self.dir)/"db2.json")); np_,ne=t2.import_data(data)
        self.assertEqual((np_,ne),(2,1)); self.assertEqual(len(t2.list_entries()),1)
    def test_import_unknown_project(self):
        bad={"version":1,"projects":[],"entries":[{"id":1,"project":"Ghost","task":"x","start":"2026-12-29T09:00:00Z","end":"2026-12-29T10:00:00Z"}]}
        with self.assertRaises(ChronoError): self.t.import_data(bad)
    def test_import_bad_version(self):
        with self.assertRaises(ChronoError): self.t.import_data({"version":99})
    def test_import_duplicate_ids(self):
        e={"id":1,"project":"Alpha","task":"x","start":"2026-12-29T09:00:00Z","end":"2026-12-29T10:00:00Z"}
        bad={"version":1,"projects":[{"name":"Alpha","rate":"0"}],"entries":[e,e]}
        with self.assertRaises(ChronoError): self.t.import_data(bad)
    def test_markdown_report(self):
        out=exporters.to_markdown(self.t.summary(),self.t.list_entries()); self.assertIn("By project",out); self.assertIn("Alpha",out)

class TestStore(Base):
    def test_corruption_preserved(self):
        p=Path(self.dir)/"bad.json"; p.write_text("{oops"); t=Tracker(str(p))
        with self.assertRaises(ChronoError): t.list_projects()
        self.assertEqual(p.read_text(),"{oops")
    def test_persistence(self):
        self.t.add_manual("Alpha","x",T0,T0+timedelta(hours=1)); t2=Tracker(self.db); self.assertEqual(len(t2.list_entries()),1)
    def test_backup_created(self):
        self.t.add_project("Gamma"); self.assertTrue(Path(self.db+".bak").exists())

class TestCLI(Base):
    def cli(self,*a):
        out=io.StringIO(); code=run(["--db",self.db,*a],out=out); return code,out.getvalue()
    def test_project_and_timer_flow(self):
        self.assertEqual(self.cli("project","add","Web","--rate","50")[0],0)
        self.assertEqual(self.cli("start","Web","Build")[0],0)
        code,out=self.cli("status"); self.assertIn("running",out)
        self.assertEqual(self.cli("stop")[0],0)
    def test_demo(self):
        code,out=self.cli("demo"); self.assertEqual(code,0); self.assertIn("demo:",out); self.assertIn("earnings 225.00",out)
    def test_stats_empty(self):
        code,out=self.cli("stats"); self.assertEqual(code,0); self.assertIn("entries: 0",out)
    def test_unknown_project_exit1(self):
        code,_=self.cli("start","Nope","x"); self.assertEqual(code,1)
    def test_export_csv(self):
        code,out=self.cli("export","csv"); self.assertEqual(code,0); self.assertIn("id,project,task",out)
    def test_version_flag(self):
        with self.assertRaises(SystemExit): run(["--version"],out=io.StringIO())

if __name__=="__main__": unittest.main()
