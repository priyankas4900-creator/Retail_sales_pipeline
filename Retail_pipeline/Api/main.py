from fastapi import FastAPI, HTTPException, Query
from sqlalchemy import create_engine, text
from pipeline import config

app = FastAPI()
engine = create_engine(config.DB_URL)

REAL_SALES = "f.is_non_product = 0 AND f.price_gbp > 0"


def run_sql(sql, params=None):
    """Run a SQL query in MySQL and give back the rows as a list of dictionaries."""
    with engine.connect() as conn:
        result = conn.execute(text(sql), params or {})
        return [dict(row._mapping) for row in result]


def check_month(month):
    """A month must look like 201103 (YYYYMM). Otherwise return error 422."""
    if len(month) != 6 or not month.isdigit() or not (1 <= int(month[4:]) <= 12):
        raise HTTPException(status_code=422, detail="Month must look like 201103")
    return int(month)


@app.get("/health")
def health():
    try:
        run_sql("SELECT 1")
        return {"status": "OK", "database": "connected"}
    except Exception:
        return {"status": "OK", "database": "not connected"}


@app.get("/customers/{customer_id}/summary")
def customer_summary(customer_id: int):
    customer = run_sql("""
        SELECT c.customer_id, c.country_name AS country, co.region
        FROM dim_customer c
        JOIN dim_country co ON co.country_name = c.country_name
        WHERE c.customer_id = :id""", {"id": customer_id})
    if customer_id == 0 or not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    totals = run_sql(f"""
        SELECT MIN(d.full_date) AS first_order_date,
               MAX(d.full_date) AS last_order_date,
               COUNT(DISTINCT f.invoice_no) AS number_of_invoices,
               SUM(f.gross_gbp) AS total_spend_gbp,
               SUM(f.gross_usd) AS total_spend_usd
        FROM fact_invoice_line f
        JOIN dim_date d ON d.date_key = f.date_key
        WHERE f.customer_id = :id AND f.is_cancellation = 0 AND {REAL_SALES}""",
        {"id": customer_id})
    return {**customer[0], **totals[0]}


@app.get("/products/top")
def top_products(month: str, limit: int = Query(10, ge=1, le=100)):   
    month_number = check_month(month)
    return run_sql(f"""
        SELECT f.stock_code, p.description, SUM(f.gross_usd) AS revenue_usd
        FROM fact_invoice_line f
        JOIN dim_date d ON d.date_key = f.date_key
        JOIN dim_product p ON p.stock_code = f.stock_code
        WHERE d.month_key = :month AND {REAL_SALES}
        GROUP BY f.stock_code, p.description
        ORDER BY revenue_usd DESC
        LIMIT :limit""", {"month": month_number, "limit": limit})


@app.get("/kpis/monthly")
def monthly_kpis(start: str, end: str, region: str = None):
    start_number = check_month(start)
    end_number = check_month(end)
    sql = f"""
        SELECT d.month_key AS month,
               COUNT(DISTINCT CASE WHEN f.is_cancellation = 0 THEN f.invoice_no END) AS number_of_invoices,
               SUM(f.quantity) AS units_sold,
               SUM(f.gross_gbp) AS revenue_gbp,
               SUM(f.gross_usd) AS revenue_usd
        FROM fact_invoice_line f
        JOIN dim_date d ON d.date_key = f.date_key
        JOIN dim_country c ON c.country_name = f.country_name
        WHERE d.month_key BETWEEN :start AND :end AND {REAL_SALES}"""
    params = {"start": start_number, "end": end_number}
    if region:                                    
        sql += " AND c.region = :region"
        params["region"] = region
    sql += " GROUP BY d.month_key ORDER BY d.month_key"
    return run_sql(sql, params)


@app.get("/data-quality/summary")
def data_quality_summary():
    return run_sql("""SELECT rule_code, COUNT(*) AS issues
                      FROM data_quality_issue GROUP BY rule_code ORDER BY rule_code""")
