---
name: flight-search
description: Run the script-first Google Flights workflow used in this workspace for recurring fare searches. Use when a user asks for cheapest flight options, date-window scans, fixed-trip-length combinations, or ranked shortlists by price. Execute bundled script `scripts/google-flights-search.py` with route/date constraints, stops/cabin filters, optional two-weekend requirement, and JSON/CSV outputs.
---

# Flight Search (Google Flights Script-First)

Use the proven local process: run scripted Google Flights date-search, filter by constraints, then present ranked options clearly.

## Non-Negotiables

- Use bundled script first (`scripts/google-flights-search.py`), not manual browser clicking.
- Keep Google Flights (`fli`) as default engine.
- Do not auto-switch to other providers unless the user explicitly asks.
- Return top cheapest options sorted by price.
- Mention that fares are live and can change.

## Inputs to Capture

Required:
- Origin IATA code (`--origin`)
- Destination IATA code (`--destination`)
- Date window start/end (`--start`, `--end`)

High-impact:
- Trip length in nights (`--nights`)
- Adults (`--adults`)
- Cabin (`--cabin`)
- Max stops (`--max-stops`)
- Currency (`--currency`)
- Whether trip must include two weekends (`--require-two-weekends`)
- Number of options requested (`--top`)

## Command Workflow

Follow templates in `references/commands.md`.

Default flow:
1. Ensure `flights` package is installed.
2. Run script with user constraints and export JSON/CSV.
3. Read top-N cheapest rows.
4. Present shortlist using `references/response-template.md`.

## Ranking + Filtering

- Script already sorts ascending by price.
- Apply hard filters first (stops, cabin, nights, date window).
- If `--require-two-weekends` is enabled, discard options without two weekends.
- If user asks for fewer options than results, return cheapest N only.

## Failure Handling

If no results:
- Confirm IATA codes and date range.
- Relax one constraint at a time (stops, cabin, nights, two-weekends).
- Re-run once and report which constraint was relaxed.

If dependency missing:
- Install `flights` package via the command in `references/commands.md`.
- Re-run original query.

## Output Requirements

- Provide 5-10 options by default unless user asks otherwise.
- Include per option: departure date, return date, total price, currency, stop limit context.
- Link policy:
  - If returned options <= 5: include booking/search link for each option.
  - If returned options > 5: suppress links and state that links are available on request to avoid overwhelming output.
- Include quick caveat that prices are dynamic.
- Add UTC freshness timestamp.

When posting on Discord, use bullets (no markdown tables).
