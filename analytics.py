"""Reproducible fictional retail dataset and parameterized SQL analytics."""
import sqlite3
import numpy as np
import pandas as pd

REGIONS = ("North", "South", "West", "East")
PRODUCTS = (("Office supplies", 24, 13), ("Electronics", 135, 95),
            ("Furniture", 220, 150), ("Accessories", 48, 23))

def create_database(seed=42, n=2400):
    rng = np.random.default_rng(seed)
    db = sqlite3.connect(":memory:")
    db.execute("""CREATE TABLE sales (
        order_id INTEGER PRIMARY KEY, order_date TEXT NOT NULL,
        region TEXT NOT NULL, category TEXT NOT NULL,
        units INTEGER NOT NULL CHECK(units > 0),
        revenue_cents INTEGER NOT NULL, cost_cents INTEGER NOT NULL)""")
    rows = []
    for i in range(n):
        category, price, cost = PRODUCTS[int(rng.integers(len(PRODUCTS)))]
        units = int(rng.integers(1, 7))
        date = pd.Timestamp("2025-01-01") + pd.Timedelta(days=int(rng.integers(365)))
        discount = int(rng.choice([0, 0, 5, 10, 15]))
        rows.append((i+1, date.strftime("%Y-%m-%d"), str(rng.choice(REGIONS)),
                     category, units, price*units*(100-discount), cost*units*100))
    db.executemany("INSERT INTO sales VALUES (?,?,?,?,?,?,?)", rows)
    db.commit()
    return db

def report(db, start, end, regions, categories):
    if start > end:
        raise ValueError("Start must precede end")
    regions, categories = tuple(regions), tuple(categories)
    where = "order_date BETWEEN ? AND ?"
    params = [str(start), str(end)]
    for column, values in (("region",regions),("category",categories)):
        if not values:
            where += " AND 0=1"
        else:
            where += f" AND {column} IN ({','.join('?' for _ in values)})"
            params.extend(values)
    def query(sql):
        return pd.read_sql_query(sql, db, params=params)
    totals = query(f"""SELECT COUNT(*) AS orders, COALESCE(SUM(units),0) AS units,
       COALESCE(SUM(revenue_cents),0)/100.0 AS revenue,
       COALESCE(SUM(revenue_cents-cost_cents),0)/100.0 AS profit
       FROM sales WHERE {where}""").iloc[0].to_dict()
    monthly = query(f"""SELECT substr(order_date,1,7) AS month,
       SUM(revenue_cents)/100.0 AS revenue,
       SUM(revenue_cents-cost_cents)/100.0 AS profit
       FROM sales WHERE {where} GROUP BY month ORDER BY month""")
    breakdown = query(f"""SELECT category, SUM(revenue_cents)/100.0 AS revenue,
       SUM(revenue_cents-cost_cents)/100.0 AS profit
       FROM sales WHERE {where} GROUP BY category ORDER BY revenue DESC""")
    regional = query(f"""SELECT region, SUM(revenue_cents)/100.0 AS revenue
       FROM sales WHERE {where} GROUP BY region ORDER BY revenue DESC""")
    detail = query(f"""SELECT order_id, order_date, region, category, units,
       revenue_cents/100.0 AS revenue, (revenue_cents-cost_cents)/100.0 AS profit
       FROM sales WHERE {where} ORDER BY order_date, order_id""")
    totals["margin"] = totals["profit"]/totals["revenue"] if totals["revenue"] else 0
    return totals, monthly, breakdown, regional, detail
