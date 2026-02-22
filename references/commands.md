# Flight Search Command Playbook

Copy/paste commands for the script-first process.

## 1) Install dependency (one-time)

```bash
PIP_BREAK_SYSTEM_PACKAGES=1 python3 -m pip install --user flights
```

## 2) Standard date-window scan

```bash
python3 scripts/google-flights-search.py \
  --origin <IATA_FROM> --destination <IATA_TO> \
  --start <YYYY-MM-DD> --end <YYYY-MM-DD> \
  --nights <NIGHTS> --top <N> --adults <N_ADULTS> \
  --cabin economy --max-stops 1 --currency EUR \
  --json-out /tmp/flight-search.json --csv-out /tmp/flight-search.csv
```

## 3) Two-weekend constraint

```bash
python3 scripts/google-flights-search.py \
  --origin <IATA_FROM> --destination <IATA_TO> \
  --start <YYYY-MM-DD> --end <YYYY-MM-DD> \
  --nights <NIGHTS> --top <N> --adults <N_ADULTS> \
  --cabin economy --max-stops 1 --currency EUR \
  --require-two-weekends \
  --json-out /tmp/flight-search.json --csv-out /tmp/flight-search.csv
```

## 4) Quick run (terminal only)

```bash
python3 scripts/google-flights-search.py \
  --origin VIE --destination PMI \
  --start 2026-09-01 --end 2026-09-30 \
  --nights 7 --top 10 --adults 1 \
  --cabin economy --max-stops 1 --currency EUR
```

## Parameter notes

- `--max-stops`: `0` non-stop, `1` <=1 stop, `2` <=2 stops
- `--cabin`: economy | premium_economy | business | first
- `--nights`: fixed trip duration for all returned combinations
- `--top`: how many cheapest options to print
