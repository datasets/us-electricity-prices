"""Build US electricity prices, sales and revenue by state and sector from EIA-861M.

Source: https://www.eia.gov/electricity/data/eia861m/xls/sales_revenue.xlsx
(Form EIA-861M, sales to ultimate customers, monthly from January 2010).

Writes:
  data/monthly-by-state.csv  one row per state, sector and month
  data/monthly-us.csv        one row per sector and month, US total
  data/annual-by-state.csv   one row per state, sector and year (current year
                             to date); price = revenue / sales for the year

Run: python3 scripts/build.py [path/to/sales_revenue.xlsx]
"""
import csv
import hashlib
import io
import json
import sys
import urllib.request
from pathlib import Path

import openpyxl

URL = "https://www.eia.gov/electricity/data/eia861m/xls/sales_revenue.xlsx"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
ROOT = Path(__file__).resolve().parent.parent
SECTORS = ["residential", "commercial", "industrial", "transportation", "total"]


def fetch(path=None):
    if path:
        return Path(path).read_bytes()
    req = urllib.request.Request(URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def fmt(v, nd=2):
    if v is None or v == "" or v == ".":
        return ""
    s = f"{float(v):.{nd}f}"
    if "." in s:  # only trim decimals: a whole number such as 451210 keeps its zeros
        s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def check_header(ws, first):
    head = [list(r) for r in ws.iter_rows(min_row=1, max_row=3, values_only=True)]
    sectors = [str(v).lower() for v in head[0][first:] if v]
    assert sectors == SECTORS, (ws.title, sectors)
    assert head[1][first:first + 4] == ("Revenue", "Sales", "Customers", "Price") or list(head[1][first:first + 4]) == ["Revenue", "Sales", "Customers", "Price"], head[1]
    assert head[2][first:first + 4] == ("Thousand Dollars", "Megawatthours", "Count", "Cents/kWh") or list(head[2][first:first + 4]) == ["Thousand Dollars", "Megawatthours", "Count", "Cents/kWh"], head[2]


def sector_values(r, first, i):
    rev, sales, cust, price = r[first + 4 * i:first + 4 * i + 4]
    # EIA puts 0 price where a sector has no sales (transportation in most states).
    if not sales:
        price = None
    return rev, sales, cust, price


def main():
    raw = fetch(sys.argv[1] if len(sys.argv) > 1 else None)
    wb = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)

    ws = wb["Monthly-States"]
    check_header(ws, 4)
    monthly, annual = [], {}
    for r in ws.iter_rows(min_row=4, values_only=True):
        if not isinstance(r[0], int):
            continue
        year, month, state, status = r[0], r[1], r[2], r[3]
        for i, sector in enumerate(SECTORS):
            rev, sales, cust, price = sector_values(r, 4, i)
            monthly.append([f"{year}-{month:02d}", state, sector, fmt(rev), fmt(sales), fmt(cust, 0), fmt(price), status.lower()])
            a = annual.setdefault((year, state, sector), [0.0, 0.0, set(), set()])
            a[0] += float(rev or 0)
            a[1] += float(sales or 0)
            a[2].add(month)
            a[3].add(status.lower())
    if len(monthly) < 50000:
        sys.exit(f"Only {len(monthly)} monthly rows; refusing to build")
    monthly.sort(key=lambda x: (x[0], x[1], SECTORS.index(x[2])))

    ws = wb["US-YTD"]
    check_header(ws, 3)
    us = []
    for r in ws.iter_rows(min_row=4, values_only=True):
        if not isinstance(r[0], int):
            continue
        year, month, status = r[0], r[1], r[2]
        if not isinstance(month, int):  # "." rows are year-to-date totals
            continue
        for i, sector in enumerate(SECTORS):
            rev, sales, cust, price = sector_values(r, 3, i)
            us.append([f"{year}-{month:02d}", sector, fmt(rev), fmt(sales), fmt(cust, 0), fmt(price), status.lower()])
    us.sort(key=lambda x: (x[0], SECTORS.index(x[1])))

    ann = []
    for (year, state, sector), (rev, sales, months, statuses) in sorted(annual.items(), key=lambda kv: (kv[0][0], kv[0][1], SECTORS.index(kv[0][2]))):
        price = rev / sales * 100 if sales else None  # thousand $ per MWh = $ per kWh; x100 = cents
        status = "preliminary" if "preliminary" in statuses else "final"
        ann.append([year, len(months), state, sector, fmt(rev), fmt(sales), fmt(price), status])

    out = ROOT / "data"
    head = ["revenue_thousand_usd", "sales_mwh", "customers", "price_cents_per_kwh", "status"]
    for fname, rows, h in [
        ("monthly-by-state.csv", monthly, ["date", "state", "sector"] + head),
        ("monthly-us.csv", us, ["date", "sector"] + head),
        ("annual-by-state.csv", ann, ["year", "months", "state", "sector", "revenue_thousand_usd", "sales_mwh", "price_cents_per_kwh", "status"]),
    ]:
        with open(out / fname, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(h)
            w.writerows(rows)

    latest = max(x[0] for x in monthly)
    dp_path = ROOT / "datapackage.json"
    if dp_path.exists():
        dp = json.loads(dp_path.read_text())
        dp["sources"][0]["version"] = f"data to {latest}; sha256 {hashlib.sha256(raw).hexdigest()}"
        dp_path.write_text(json.dumps(dp, indent=2, ensure_ascii=False) + "\n")
    print(f"latest {latest}: {len(monthly)} state rows, {len(us)} US rows, {len(ann)} annual rows")


if __name__ == "__main__":
    main()
