# US Grid Demand vs. Weather: Data Pipeline

A data pipeline that ingests hourly electricity grid data from the U.S. Energy Information
Administration (EIA) and historical weather from Open-Meteo for 7 major U.S. grid operators.

**Status:** In progress. Extraction is complete; loading into Snowflake is next.

## Business questions
- How does temperature drive electricity demand in different U.S. regions?
- How accurate are grid operators' day-ahead demand forecasts, especially in extreme weather?

## Architecture

    EIA API  ──┐
               ├─> Python extract ─> raw JSON (data/raw) ─> Snowflake (planned) ─> modeled tables ─> analysis
    Open-Meteo ┘

## Data sources
| Source | Data | Notes |
|---|---|---|
| EIA API v2 (Form EIA-930) | Hourly demand, day-ahead forecast, net generation, interchange | Free API key; paged (5,000 rows per call); UTC |
| Open-Meteo historical API | Hourly temperature and humidity | No key; one call per location; requested in GMT to match EIA |

## Regions
| Code | Grid operator | Weather city |
|---|---|---|
| ISNE | ISO New England | Boston |
| NYIS | New York ISO | New York City |
| PJM | PJM Interconnection | Philadelphia |
| MISO | Midcontinent ISO | Indianapolis |
| ERCO | ERCOT (Texas) | Dallas |
| CISO | California ISO | San Francisco |
| SWPP | Southwest Power Pool | Oklahoma City |

One weather city per region is a v1 simplification. Large regions like PJM and MISO span many
climates; a planned improvement is a population-weighted average of several cities.

## Project structure
    src/
      config.py            regions, weather locations, date range (single source of truth)
      discover_eia.py      lists EIA routes, measures and regions
      explore_eia.py       first look at EIA data for one region
      explore_weather.py   first look at Open-Meteo data for one city
      extract_eia.py       extracts all regions with paging; skips files already extracted
      extract_weather.py   extracts weather for all regions
    data/raw/              raw API responses (not committed; regenerate with the extract scripts)

## How to run
1. Install [uv](https://docs.astral.sh/uv/)
2. `uv sync` to create the environment from the lock file
3. Get a free EIA API key at https://www.eia.gov/opendata/ and put it in `.env` (see `.env.example`)
4. Run the extracts:
   ```
   uv run python src/extract_eia.py
   uv run python src/extract_weather.py
   ```

## Data quality findings so far
- EIA data is reported by grid operators and has gaps: only PJM was complete for Aug–Oct 2026.
  Example: ISNE is missing Total Interchange for 3 hours.
- Validation rule found in the data: Net Generation − Demand ≈ Total Interchange.
  Planned use: check every hour, and derive missing interchange values (flagged as derived).
- Weather data is modeled, not measured: complete for every hour, but values are estimates
  for the nearest grid cell (~5 km from the requested point).

## Roadmap
- [x] Extract EIA grid data (7 regions, paged, rerunnable)
- [x] Extract weather data (7 cities)
- [ ] Load raw data into Snowflake
- [ ] Transform: typed staging tables, data quality checks, star schema
- [ ] Incremental loads
- [ ] Orchestration (Azure Data Factory, Airflow)
- [ ] Analysis: demand vs. temperature, forecast accuracy

## Attribution
- Grid data: U.S. Energy Information Administration, Form EIA-930
- [Weather data by Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0)