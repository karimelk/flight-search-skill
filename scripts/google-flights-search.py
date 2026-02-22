#!/usr/bin/env python3
"""
Google Flights script-first search using the `flights` (fli) Python package.
No non-Google fallback is used.

Example:
  python3 scripts/google-flights-search.py \
    --origin VIE --destination HER \
    --start 2026-09-01 --end 2026-09-30 \
    --nights 9 --top 10 --adults 1 --cabin economy --max-stops 1 \
    --require-two-weekends
"""

from __future__ import annotations

import argparse
import csv
import json
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta
from typing import List
from urllib.request import Request, urlopen

from fli.core.builders import build_date_search_segments
from fli.models.airport import Airport
from fli.models.google_flights.base import MaxStops, PassengerInfo, SeatType
from fli.models.google_flights.dates import DateSearchFilters
from fli.search.dates import DatePrice, SearchDates


@dataclass
class Deal:
    departure_date: str
    return_date: str
    price: float
    currency: str
    nights: int
    weekends_in_trip: int
    booking_link: str
    source: str = "google-flights/fli"


def google_flights_link(origin: str, destination: str, dep: str, ret: str) -> str:
    q = f"{origin} to {destination} {dep} return {ret} economy"
    from urllib.parse import quote
    return f"https://www.google.com/travel/flights?q={quote(q)}"


def get_usd_to_eur_rate() -> float:
    req = Request(
        "https://api.frankfurter.app/latest?from=USD&to=EUR",
        headers={"User-Agent": "openclaw-flight-search/1.0"},
    )
    with urlopen(req, timeout=10) as r:
        payload = json.loads(r.read().decode("utf-8"))
    return float(payload["rates"]["EUR"])


def to_airport(code: str) -> Airport:
    code = code.upper().strip()
    try:
        return getattr(Airport, code)
    except AttributeError as exc:
        raise ValueError(f"Unknown IATA code for fli Airport enum: {code}") from exc


def weekend_days_between(start: date, end: date) -> int:
    # inclusive date span for trip visualization
    d = start
    count = 0
    while d <= end:
        if d.weekday() >= 5:  # Sat/Sun
            count += 1
        d += timedelta(days=1)
    return count


def max_stops_enum(max_stops: int) -> MaxStops:
    if max_stops <= 0:
        return MaxStops.NON_STOP
    if max_stops == 1:
        return MaxStops.ONE_STOP_OR_FEWER
    return MaxStops.TWO_OR_FEWER_STOPS


def seat_enum(cabin: str) -> SeatType:
    mapping = {
        "economy": SeatType.ECONOMY,
        "premium_economy": SeatType.PREMIUM_ECONOMY,
        "business": SeatType.BUSINESS,
        "first": SeatType.FIRST,
    }
    return mapping[cabin]


def run_search(
    origin: str,
    destination: str,
    start: date,
    end: date,
    nights: int,
    adults: int,
    cabin: str,
    max_stops: int,
    require_two_weekends: bool,
    target_currency: str,
) -> List[Deal]:
    origin_airport = to_airport(origin)
    destination_airport = to_airport(destination)

    # fli duration for round trips is effectively number of nights in returned table.
    segments, trip_type = build_date_search_segments(
        origin_airport,
        destination_airport,
        start.isoformat(),
        trip_duration=nights,
        is_round_trip=True,
    )

    filters = DateSearchFilters(
        trip_type=trip_type,
        passenger_info=PassengerInfo(adults=adults),
        flight_segments=segments,
        stops=max_stops_enum(max_stops),
        seat_type=seat_enum(cabin),
        from_date=start.isoformat(),
        to_date=end.isoformat(),
        duration=nights,
    )

    results: List[DatePrice] | None = SearchDates().search(filters)
    if not results:
        return []

    usd_to_eur = get_usd_to_eur_rate() if target_currency == "EUR" else 1.0

    deals: List[Deal] = []
    for row in results:
        dep_dt: datetime = row.date[0]
        ret_dt: datetime = row.date[1]
        dep = dep_dt.date()
        ret = ret_dt.date()

        wknd_days = weekend_days_between(dep, ret)
        weekends_in_trip = 2 if wknd_days >= 4 else 1 if wknd_days >= 2 else 0

        if require_two_weekends and weekends_in_trip < 2:
            continue

        raw_price_usd = float(row.price)
        conv_price = raw_price_usd * usd_to_eur if target_currency == "EUR" else raw_price_usd

        dep_s = dep.isoformat()
        ret_s = ret.isoformat()
        deals.append(
            Deal(
                departure_date=dep_s,
                return_date=ret_s,
                price=round(conv_price, 2),
                currency=target_currency,
                nights=nights,
                weekends_in_trip=weekends_in_trip,
                booking_link=google_flights_link(origin.upper(), destination.upper(), dep_s, ret_s),
            )
        )

    deals.sort(key=lambda x: x.price)
    return deals


def write_csv(path: str, deals: List[Deal]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        fieldnames = list(asdict(deals[0]).keys()) if deals else [
            "departure_date",
            "return_date",
            "price",
            "currency",
            "nights",
            "weekends_in_trip",
            "booking_link",
            "source",
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for d in deals:
            writer.writerow(asdict(d))


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Google Flights script-only search (fli package)")
    p.add_argument("--origin", required=True)
    p.add_argument("--destination", required=True)
    p.add_argument("--start", required=True, help="YYYY-MM-DD")
    p.add_argument("--end", required=True, help="YYYY-MM-DD")
    p.add_argument("--nights", type=int, default=5, help="Trip nights (default: 5)")
    p.add_argument("--top", type=int, default=10)
    p.add_argument("--adults", type=int, default=1)
    p.add_argument("--cabin", choices=["economy", "premium_economy", "business", "first"], default="economy")
    p.add_argument("--max-stops", type=int, default=1, help="0=non-stop,1=<=1 stop,2=<=2 stops")
    p.add_argument("--require-two-weekends", action="store_true")
    p.add_argument("--currency", choices=["USD", "EUR"], default="EUR")
    p.add_argument("--json-out")
    p.add_argument("--csv-out")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    start = date.fromisoformat(args.start)
    end = date.fromisoformat(args.end)
    if end < start:
        raise ValueError("--end must be on/after --start")

    deals = run_search(
        origin=args.origin,
        destination=args.destination,
        start=start,
        end=end,
        nights=args.nights,
        adults=args.adults,
        cabin=args.cabin,
        max_stops=args.max_stops,
        require_two_weekends=args.require_two_weekends,
        target_currency=args.currency,
    )

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump([asdict(d) for d in deals], f, indent=2)
    if args.csv_out:
        write_csv(args.csv_out, deals)

    top = deals[: max(0, args.top)]
    if not top:
        print("No results found.")
        return 1

    symbol = "€" if args.currency == "EUR" else "$"
    print(
        f"Top {len(top)} cheapest options | {args.origin.upper()}->{args.destination.upper()} | "
        f"{args.nights} nights | max_stops<={args.max_stops} | currency={args.currency}"
    )
    for i, d in enumerate(top, start=1):
        print(
            f"{i:>2}. {symbol}{d.price:>6.2f} | {d.departure_date} -> {d.return_date} | weekends={d.weekends_in_trip}"
        )
        if len(top) <= 5:
            print(f"    link: {d.booking_link}")

    if len(top) > 5:
        print("Links available on request (suppressed to avoid overwhelming output).")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
