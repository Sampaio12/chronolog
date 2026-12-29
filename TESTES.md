# Test matrix — ChronoLog 1.0.0

Runner: `python3 -m unittest discover -s tests -v` — **52/52 PASSOU** (all passed).

| ID | Test | Expected | Obtained | Status |
|---|---|---|---|---|
| T01 | `test_demo (test_chronolog.TestCLI.test_demo)` | behaviour as described by the test name | passed | PASSOU |
| T02 | `test_export_csv (test_chronolog.TestCLI.test_export_csv)` | behaviour as described by the test name | passed | PASSOU |
| T03 | `test_project_and_timer_flow (test_chronolog.TestCLI.test_project_and_timer_flow)` | behaviour as described by the test name | passed | PASSOU |
| T04 | `test_stats_empty (test_chronolog.TestCLI.test_stats_empty)` | behaviour as described by the test name | passed | PASSOU |
| T05 | `test_version_flag (test_chronolog.TestCLI.test_version_flag)` | behaviour as described by the test name | passed | PASSOU |
| T06 | `test_csv_formula_guard (test_chronolog.TestExportImport.test_csv_formula_guard)` | behaviour as described by the test name | passed | PASSOU |
| T07 | `test_html_escapes (test_chronolog.TestExportImport.test_html_escapes)` | behaviour as described by the test name | passed | PASSOU |
| T08 | `test_import_bad_version (test_chronolog.TestExportImport.test_import_bad_version)` | behaviour as described by the test name | passed | PASSOU |
| T09 | `test_import_duplicate_ids (test_chronolog.TestExportImport.test_import_duplicate_ids)` | behaviour as described by the test name | passed | PASSOU |
| T10 | `test_import_unknown_project (test_chronolog.TestExportImport.test_import_unknown_project)` | behaviour as described by the test name | passed | PASSOU |
| T11 | `test_json_roundtrip (test_chronolog.TestExportImport.test_json_roundtrip)` | behaviour as described by the test name | passed | PASSOU |
| T12 | `test_markdown_report (test_chronolog.TestExportImport.test_markdown_report)` | behaviour as described by the test name | passed | PASSOU |
| T13 | `test_add_manual (test_chronolog.TestManual.test_add_manual)` | behaviour as described by the test name | passed | PASSOU |
| T14 | `test_adjacent_ok (test_chronolog.TestManual.test_adjacent_ok)` | behaviour as described by the test name | passed | PASSOU |
| T15 | `test_delete_unknown (test_chronolog.TestManual.test_delete_unknown)` | behaviour as described by the test name | passed | PASSOU |
| T16 | `test_edit_and_delete (test_chronolog.TestManual.test_edit_and_delete)` | behaviour as described by the test name | passed | PASSOU |
| T17 | `test_end_before_start (test_chronolog.TestManual.test_end_before_start)` | behaviour as described by the test name | passed | PASSOU |
| T18 | `test_filter_project (test_chronolog.TestManual.test_filter_project)` | behaviour as described by the test name | passed | PASSOU |
| T19 | `test_filter_since_until (test_chronolog.TestManual.test_filter_since_until)` | behaviour as described by the test name | passed | PASSOU |
| T20 | `test_filter_tag (test_chronolog.TestManual.test_filter_tag)` | behaviour as described by the test name | passed | PASSOU |
| T21 | `test_invalid_date (test_chronolog.TestManual.test_invalid_date)` | behaviour as described by the test name | passed | PASSOU |
| T22 | `test_overlap_blocked (test_chronolog.TestManual.test_overlap_blocked)` | behaviour as described by the test name | passed | PASSOU |
| T23 | `test_tags_normalized (test_chronolog.TestManual.test_tags_normalized)` | behaviour as described by the test name | passed | PASSOU |
| T24 | `test_too_long (test_chronolog.TestManual.test_too_long)` | behaviour as described by the test name | passed | PASSOU |
| T25 | `test_add_and_list (test_chronolog.TestProjects.test_add_and_list)` | behaviour as described by the test name | passed | PASSOU |
| T26 | `test_archive_hides_and_blocks_start (test_chronolog.TestProjects.test_archive_hides_and_blocks_start)` | behaviour as described by the test name | passed | PASSOU |
| T27 | `test_delete_empty_project (test_chronolog.TestProjects.test_delete_empty_project)` | behaviour as described by the test name | passed | PASSOU |
| T28 | `test_delete_project_with_entries_blocked (test_chronolog.TestProjects.test_delete_project_with_entries_blocked)` | behaviour as described by the test name | passed | PASSOU |
| T29 | `test_duplicate_case_insensitive (test_chronolog.TestProjects.test_duplicate_case_insensitive)` | behaviour as described by the test name | passed | PASSOU |
| T30 | `test_invalid_color (test_chronolog.TestProjects.test_invalid_color)` | behaviour as described by the test name | passed | PASSOU |
| T31 | `test_invalid_name (test_chronolog.TestProjects.test_invalid_name)` | behaviour as described by the test name | passed | PASSOU |
| T32 | `test_invalid_rate (test_chronolog.TestProjects.test_invalid_rate)` | behaviour as described by the test name | passed | PASSOU |
| T33 | `test_rate_quantized (test_chronolog.TestProjects.test_rate_quantized)` | behaviour as described by the test name | passed | PASSOU |
| T34 | `test_set_rate (test_chronolog.TestProjects.test_set_rate)` | behaviour as described by the test name | passed | PASSOU |
| T35 | `test_set_rate_unknown (test_chronolog.TestProjects.test_set_rate_unknown)` | behaviour as described by the test name | passed | PASSOU |
| T36 | `test_unarchive (test_chronolog.TestProjects.test_unarchive)` | behaviour as described by the test name | passed | PASSOU |
| T37 | `test_valid_color (test_chronolog.TestProjects.test_valid_color)` | behaviour as described by the test name | passed | PASSOU |
| T38 | `test_by_day (test_chronolog.TestStats.test_by_day)` | behaviour as described by the test name | passed | PASSOU |
| T39 | `test_fmt_duration (test_chronolog.TestStats.test_fmt_duration)` | behaviour as described by the test name | passed | PASSOU |
| T40 | `test_totals_and_earnings (test_chronolog.TestStats.test_totals_and_earnings)` | behaviour as described by the test name | passed | PASSOU |
| T41 | `test_backup_created (test_chronolog.TestStore.test_backup_created)` | behaviour as described by the test name | passed | PASSOU |
| T42 | `test_corruption_preserved (test_chronolog.TestStore.test_corruption_preserved)` | behaviour as described by the test name | passed | PASSOU |
| T43 | `test_persistence (test_chronolog.TestStore.test_persistence)` | behaviour as described by the test name | passed | PASSOU |
| T44 | `test_double_start_blocked (test_chronolog.TestTimer.test_double_start_blocked)` | behaviour as described by the test name | passed | PASSOU |
| T45 | `test_empty_task_blocked (test_chronolog.TestTimer.test_empty_task_blocked)` | behaviour as described by the test name | passed | PASSOU |
| T46 | `test_running_entry_visible (test_chronolog.TestTimer.test_running_entry_visible)` | behaviour as described by the test name | passed | PASSOU |
| T47 | `test_start_stop_duration (test_chronolog.TestTimer.test_start_stop_duration)` | behaviour as described by the test name | passed | PASSOU |
| T48 | `test_start_unknown_project (test_chronolog.TestTimer.test_start_unknown_project)` | behaviour as described by the test name | passed | PASSOU |
| T49 | `test_status_after_stop_none (test_chronolog.TestTimer.test_status_after_stop_none)` | behaviour as described by the test name | passed | PASSOU |
| T50 | `test_stop_before_start_blocked (test_chronolog.TestTimer.test_stop_before_start_blocked)` | behaviour as described by the test name | passed | PASSOU |
| T52 | `test_unknown_project_exit1 (test_chronolog.TestCLI)` | behaviour as described by the test name | passed | PASSOU |
| T51 | `test_stop_without_running (test_chronolog.TestTimer.test_stop_without_running)` | behaviour as described by the test name | passed | PASSOU |

## Adversarial / edge probes (independent audit)

| ID | Probe | Result | Status |
|---|---|---|---|
| A01 | CSV formula injection (`=cmd` in note) | neutralised with `'` prefix in CSV export | PASSOU |
| A02 | HTML injection (`<script>` in task) | escaped to `&lt;script&gt;` in HTML export | PASSOU |
| A03 | Corrupted store file | error raised, file preserved byte-for-byte, never overwritten | PASSOU |
| A04 | Overlapping manual entries | rejected; adjacent (touching) entries accepted | PASSOU |
| A05 | Second timer while one is running | rejected | PASSOU |
| A06 | Import with unknown project / duplicate ids / 2 running entries | rejected atomically (nothing imported) | PASSOU |
| A07 | Invalid rates (`NaN`, `1e999`, negative) | rejected | PASSOU |
| A08 | Entry longer than 7 days / end <= start | rejected | PASSOU |

## Known limitations
- Single-user JSON store; no multi-process locking (documented, by design for a local tool).
- Timestamps are normalised to UTC.
