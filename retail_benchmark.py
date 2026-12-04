"""Reproducible SQL analysis of UCI Online Retail, not audited accounts."""
import argparse
import hashlib
import io
import json
import sqlite3
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile
from decimal import Decimal, ROUND_HALF_UP
import pandas as pd

SOURCE = "https://archive.ics.uci.edu/static/public/352/online%2Bretail.zip"
COLUMNS = ["InvoiceNo","Quantity","InvoiceDate","UnitPrice","Country"]
LIMIT = 64 * 1024 * 1024

def download(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".partial")
    try:
        with urlopen(SOURCE, timeout=90) as response, tmp.open("wb") as target:
            size = 0
            while chunk := response.read(1024*1024):
                size += len(chunk)
                if size > LIMIT:
                    raise ValueError("Archive exceeds size limit")
                target.write(chunk)
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)

def read_source(path):
    if path.suffix.lower() == ".xlsx":
        return pd.read_excel(path, usecols=COLUMNS, engine="openpyxl")
    with ZipFile(path) as archive:
        files = [info for info in archive.infolist() if info.filename.lower().endswith(".xlsx")]
        if len(files) != 1 or files[0].file_size > LIMIT:
            raise ValueError("Expected one bounded workbook")
        return pd.read_excel(io.BytesIO(archive.read(files[0])), usecols=COLUMNS, engine="openpyxl")

def analyze(frame):
    missing = set(COLUMNS) - set(frame.columns)
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    records = []
    rejected = 0
    for invoice, quantity, date, price, country in frame[COLUMNS].itertuples(index=False, name=None):
        if pd.isna(invoice) or pd.isna(quantity) or pd.isna(date) or pd.isna(price) or pd.isna(country):
            rejected += 1
            continue
        try:
            q = Decimal(str(quantity))
            p = Decimal(str(price))
            stamp = pd.Timestamp(date)
            if not q.is_finite() or not p.is_finite() or q != q.to_integral_value() or q == 0 or p <= 0:
                rejected += 1
                continue
            cancelled = str(invoice).upper().startswith("C")
            # Ambiguous positive cancellation rows are excluded, not counted as sales.
            if cancelled and q > 0:
                rejected += 1
                continue
            pennies = int((abs(q)*p*100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
            records.append((str(invoice),stamp.strftime("%Y-%m-%d"),str(country),int(q),pennies if q>0 else -pennies))
        except (ValueError, ArithmeticError, OverflowError):
            rejected += 1
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE lines (invoice TEXT, day TEXT, country TEXT, quantity INTEGER, pennies INTEGER)")
        db.executemany("INSERT INTO lines VALUES (?,?,?,?,?)", records)
        db.execute("CREATE INDEX ix_day ON lines(day)")
        totals = db.execute("""SELECT COUNT(*), COUNT(DISTINCT CASE WHEN quantity>0 THEN invoice END),
          COALESCE(SUM(CASE WHEN quantity>0 THEN pennies ELSE 0 END),0),
          COALESCE(-SUM(CASE WHEN quantity<0 THEN pennies ELSE 0 END),0),
          COALESCE(SUM(pennies),0), MIN(day), MAX(day) FROM lines""").fetchone()
        monthly = db.execute("""SELECT substr(day,1,7), SUM(CASE WHEN quantity>0 THEN pennies ELSE 0 END),
          -SUM(CASE WHEN quantity<0 THEN pennies ELSE 0 END), SUM(pennies)
          FROM lines GROUP BY 1 ORDER BY 1""").fetchall()
        countries = db.execute("SELECT country,SUM(pennies) FROM lines GROUP BY country ORDER BY 2 DESC,country LIMIT 10").fetchall()
    count, invoices, sales, negative, net, first, last = totals
    assert count+rejected==len(frame)
    assert sales-negative==net==sum(row[3] for row in monthly)
    return {"source_rows":len(frame),"included_rows":count,"excluded_rows":rejected,
            "positive_invoices":invoices,"currency":"GBP","positive_value_pence":sales,
            "negative_value_pence":negative,"net_line_value_pence":net,"first_date":first,"last_date":last,
            "monthly":[dict(zip(("month","positive_pence","negative_pence","net_pence"),row)) for row in monthly],
            "top_countries":[{"country":name,"net_pence":value} for name,value in countries]}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",type=Path,default=Path("data/online-retail.zip"))
    parser.add_argument("--download",action="store_true")
    parser.add_argument("--output",type=Path,default=Path("reports/retail.json"))
    args=parser.parse_args()
    if args.download and not args.archive.exists():
        download(args.archive)
    frame=read_source(args.archive)
    if len(frame)!=541909:
        raise ValueError(f"Expected 541909 rows, got {len(frame)}")
    result=analyze(frame)
    with args.archive.open("rb") as stream:
        result["archive_sha256"]=hashlib.file_digest(stream,"sha256").hexdigest()
    result["source_doi"]="10.24432/C5BW33"
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))
if __name__=="__main__":
    main()
