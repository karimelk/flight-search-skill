# Response Template (Flight Search)

Use this for user-facing results.

## Quick Summary
- **Cheapest found:** <price + route + dates>
- **Best overall for constraints:** <option>
- **Notable alt:** <option>

## Top Options

### 1) <Price> — <Departure Date> → <Return Date>
- **Stops limit used:** <=<max-stops>
- **Cabin:** <cabin>
- **Why notable:** <short reason>
- **Booking/search link:** <link when total options <=5>

### 2) <Price> — <Departure Date> → <Return Date>
- **Stops limit used:** <=<max-stops>
- **Cabin:** <cabin>
- **Why notable:** <short reason>
- **Booking/search link:** <link when total options <=5>

### 3) <Price> — <Departure Date> → <Return Date>
- **Stops limit used:** <=<max-stops>
- **Cabin:** <cabin>
- **Why notable:** <short reason>
- **Booking/search link:** <link when total options <=5>

## Notes
- **Data source:** Google Flights via `fli` script path
- **Freshness:** <UTC timestamp>
- **Constraint summary:** <nights, stops, cabin, window, adults>
- **Link policy used:** include links when <=5 options; otherwise note that links are available on request.
- **Caveat:** Prices are live and may change before booking.

## If No Good Matches
- Say what blocked results (date window too narrow, nights too strict, stops too strict, etc.).
- Offer 2-3 concrete relaxations.
- Ask user which relaxation to apply next.
