## Project change (Tue Nov 24)
- Switched from generated pole-inspection data to real public data:
  US grid demand (EIA) + weather (Open-Meteo)
- Business question: how does weather drive electricity demand across US grid
  regions, and how accurate are the grid operators' day-ahead forecasts?
- Skipped Postgres/Docker for now; loading straight into Snowflake in Week 2.
  Docker comes back in Week 6 for Airflow.

## Data source: EIA grid data
- Route: /v2/electricity/rto/region-data
- Frequencies: hourly (UTC), local-hourly
- Filters (facets): respondent (region), type (measure)
- Types: D = Demand, DF = Day-ahead demand forecast, NG = Net generation,
  TI = Total interchange
- 83 respondents in total

## Regions
Starting with the 7 major grid operators (ISOs/RTOs):

| Code | Operator | Weather city |
|---|---|---|
| ISNE | ISO New England | Boston |
| NYIS | New York ISO | New York City |
| PJM | PJM Interconnection | Philadelphia |
| MISO | Midcontinent ISO | Indianapolis |
| ERCO | ERCOT (Texas) | Dallas |
| CISO | California ISO | San Francisco |
| SWPP | Southwest Power Pool | Oklahoma City |

Why these:
- They cover most US electricity demand and very different climates.
- Excluded summary rows (US48, and regions like NE, NY, CAL, TEX, FLA) because
  they are totals of other respondents; including them would double count.

Known simplifications (v1):
- One weather city per region. Large regions like PJM and MISO span many
  climates. Future improvement: population-weighted average of several cities.
- City choice matters at borders: LA and Sacramento are separate operators
  (LDWP, BANC), not CISO, so San Francisco was picked for California.


  ## Data quality finding: ISNE Aug 1 – Nov 1, 2026
- Expected 8,836 rows (2,209 hours × 4 measures); got 8,833
- Total interchange (TI) missing for 3 hours (UTC):
  2026-09-11T18, 2026-10-14T20, 2026-10-14T21
- D, DF, NG complete
- Plan: in the transform step, derive missing TI as NG − D and flag it as derived
- Future automated check: every region-hour should have all 4 measures

## Data source: Open-Meteo weather
- Endpoint: https://archive-api.open-meteo.com/v1/archive (no API key)
- Params: latitude, longitude, start_date, end_date, hourly (comma-separated list), timezone=GMT
- Variables: temperature_2m (°C), relative_humidity_2m (%)
- Layout: column-oriented (parallel lists per variable), unlike EIA's list of rows
- Returns the nearest grid cell, not the exact point (Boston: ~5 km off)
- end_date includes the whole day; EIA's end includes a single hour
- Decision: keep Celsius and request timezone=GMT so hours line up with EIA (UTC)

## Date ranges: EIA vs Open-Meteo
- EIA `end` is an hour, and it's included:
  start=2026-08-01T00, end=2026-08-02T00 -> 25 hours (all of Aug 1 + Aug 2 00:00)
- Open-Meteo `end_date` is a whole day, and it's included:
  start_date=2026-08-01, end_date=2026-08-01 -> 24 hours (all of Aug 1)
- EIA extract runs to 2026-11-01T00, so the weather extract must use end_date=2026-11-01
  to cover that last hour. This adds 23 extra weather hours on Nov 1, which drop out in the join.
- Rule: when two sources define date ranges differently, make the second source fully cover
  the first. Extra rows are harmless; missing rows leave gaps.