#!/usr/bin/env python3
"""Sheet 02's two untested claims, run on a year of days from DS-001. Writes src/data/year-test.json.

  1. Late morning beats the evening peak by 6x in South Wales.
  2. The evening peak is gas.

The windows are the sheet's own: seven half-hours from 09:00 to 12:00 and seven from 16:30 to 19:30, UTC. The dates
are fixed, so the result doesn't move. DS-001's datasheet runs the first test again on every release, on the latest year.

  python3 scripts/year_test.py [folder or URL holding DS-001]     needs duckdb
"""
import json, pathlib, sys, urllib.request
import duckdb

DS001 = (sys.argv[1] if len(sys.argv) > 1 else "https://databased.business/data/ds001").rstrip("/")
OUT = pathlib.Path(__file__).resolve().parents[1] / "src/data/year-test.json"
FIRST, LAST = "2025-12-19", "2026-12-18"
THE_DAY = "2026-09-29"  # the day the sheet was written about
FUELS = ["biomass", "coal", "imports", "gas", "nuclear", "other", "hydro", "solar", "wind"]


def files():
    if not DS001.startswith("http"):
        return sorted(map(str, pathlib.Path(DS001).glob("south_wales/*.parquet")))
    req = urllib.request.Request(f"{DS001}/report.json", headers={"User-Agent": "julian-elliott.github.io year test"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return [f"{DS001}/{f['path']}" for f in json.load(r)["tables"]["south_wales"]["files"]]


con = duckdb.connect()
con.execute(f"""
CREATE TABLE hh AS
SELECT * REPLACE (make_timestamp(epoch_us("from")) AS "from"), make_timestamp(epoch_us("from"))::DATE AS d,
       strftime(make_timestamp(epoch_us("from")), '%H:%M') AS t
FROM   read_parquet({files()!r})
WHERE  make_timestamp(epoch_us("from"))::DATE BETWEEN '{FIRST}' AND '{LAST}';

CREATE TABLE day AS
SELECT d, avg(intensity_forecast) FILTER (t BETWEEN '09:00' AND '12:00') AS morning,
          avg(intensity_forecast) FILTER (t BETWEEN '16:30' AND '19:30') AS evening
FROM   hh GROUP BY 1;
""")
one = lambda sql: dict(zip([c[0] for c in con.execute(sql).description], con.execute(sql).fetchone()))  # noqa: E731
mix = ", ".join(f"mix_{f}" for f in FUELS)
evening_mix = ", ".join(f"avg(mix_{f}) AS {f}" for f in FUELS)
others = ", ".join(f for f in FUELS if f != "gas")

result = {
    "from": FIRST, "to": LAST,
    "ratio": one("""
        SELECT count(*) AS days, count(*) FILTER (evening > morning) AS evening_worse,
               count(*) FILTER (evening >= 6 * morning) AS six_times,
               round(avg(morning))::INT AS morning, round(avg(evening))::INT AS evening,
               round(avg(evening) / avg(morning), 1) AS of_averages, round(median(evening / morning), 1) AS typical FROM day"""),
    "the_day": one(f"""
        WITH r AS (SELECT d, evening / morning AS ratio, rank() OVER (ORDER BY evening / morning DESC) AS rank FROM day)
        SELECT strftime(d, '%A') AS weekday, round(ratio, 1) AS ratio, rank FROM r WHERE d = '{THE_DAY}'"""),
    "gas_at_the_peak": one(f"""
        WITH m AS (SELECT *, row_number() OVER (PARTITION BY d ORDER BY intensity_forecast DESC, "from") AS n FROM hh)
        SELECT count(*) AS days, count(*) FILTER (mix_gas = greatest({mix})) AS gas_leads,
               count(*) FILTER (t BETWEEN '16:30' AND '19:30') AS peak_in_window FROM m WHERE n = 1"""),
    "gas_in_the_evening": one(f"""
        WITH e AS (SELECT d, {evening_mix} FROM hh WHERE t BETWEEN '16:30' AND '19:30' GROUP BY 1)
        SELECT count(*) AS days, count(*) FILTER (gas > greatest({others})) AS gas_leads, round(avg(gas))::INT AS mean_share FROM e"""),
    "months": [dict(zip(("month", "days", "evening_worse", "typical"), r)) for r in con.execute("""
        SELECT strftime(d, '%m') AS month, count(*), count(*) FILTER (evening > morning), round(median(evening / morning), 2)
        FROM   day GROUP BY 1 ORDER BY 1""").fetchall()],
}
OUT.write_text(json.dumps(result, indent=1) + "\n")
print(OUT.read_text())
