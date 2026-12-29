# ChronoLog

**Local time tracking for freelancers and small teams — projects, one-tap timers, billable rates, earnings and reports. No account, no cloud, no subscription, zero dependencies.**

![ChronoLog demo](assets/demo.svg)

> Real output: `chronolog demo` → total 4h 45m, billable 3h 45m, earnings 225.00 (see `docs/demo-output.txt`).

## Why

Most time trackers lock your data in someone else's cloud and charge monthly for reports. ChronoLog keeps everything in one JSON file on your machine, computes earnings with exact decimal arithmetic, and exports to CSV/JSON/Markdown/HTML whenever you need an invoice or a report.

## Features

- **Projects** with hourly rates, colours and archive (archived projects can't start new timers)
- **Timer**: exactly one running timer at a time; `start`, `stop`, `status`
- **Manual entries** with strict validation and **overlap protection**
- **Statistics**: totals, billable vs non-billable, earnings (Decimal, no float drift), by project and by day
- **Exports**: CSV (spreadsheet formula-injection neutralised), JSON, Markdown and HTML (escaped)
- **Import**: validated, all-or-nothing — unknown projects, duplicate ids or two running entries reject the whole file
- **Safe storage**: atomic writes, `.bak` of the last good state, and a corruption guard that preserves a damaged file instead of overwriting it
- **CLI exit codes**: 0 success, 1 user error, 2 I/O or parse error — CI/script friendly

## Install

```bash
pip install .
# or run without installing:
python3 -m chronolog --help
```

Requires Python 3.10+. Standard library only.

## Quick start

```bash
chronolog --db work.json project add "Website Redesign" --rate 60
chronolog --db work.json start "Website Redesign" "Homepage layout" --tags design
chronolog --db work.json status
chronolog --db work.json stop
chronolog --db work.json add "Website Redesign" "Fix checkout bug" --start 2026-12-29T12:00:00Z --end 2026-12-29T13:15:00Z
chronolog --db work.json stats
chronolog --db work.json export md
chronolog --db work.json demo        # built-in sample data + report
```

## Architecture

```
chronolog/
  models.py     Project/Entry validation (names, rates, dates, tags)
  storage.py    atomic JSON store + .bak + corruption guard
  service.py    Tracker: projects, timer, manual entries, import
  stats.py      aggregation + Decimal earnings + duration formatting
  exporters.py  CSV / JSON / Markdown / HTML
  cli.py        argparse CLI (exit codes 0/1/2)
tests/          52 automated tests (see TESTES.md)
```

## Tests

```bash
python3 -m unittest discover -s tests -v   # 52/52 passing
```

Full test matrix, adversarial probes and known limitations: [TESTES.md](TESTES.md).

## Known limitations

- Single-user local store; no multi-process locking (by design).
- Timestamps are normalised to UTC; rates are plain numbers in your own currency.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Zero-dependency rule: standard library only.

## License

MIT — © 2026 Marcelo Sampaio Rego. See [LICENSE](LICENSE).
