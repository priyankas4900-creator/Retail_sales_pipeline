import pandas as pd
from sqlalchemy import create_engine
from pipeline import config


def create_tables(engine):
    """Run schema.sql: it deletes the old tables and makes new empty ones.
    That is why running the pipeline twice does not double the rows."""
    sql_text = open(config.SQL_FILE).read()
    with engine.begin() as conn:
        for statement in sql_text.split(";"):      
            if statement.strip():
                conn.exec_driver_sql(statement)

def make_tables(df, issues):
    """Cut the clean table into the 6 tables we store in MySQL."""
    
    dim_country = df[["country_name", "region"]].drop_duplicates("country_name")
    dim_customer = df.groupby("customer_id")["country_name"].last().reset_index()
    dim_product = df.groupby("stock_code")["description"].first().reset_index()

    days = pd.date_range(df["day"].min(), df["day"].max())      
    dim_date = pd.DataFrame({"date_key": days.strftime("%Y%m%d").astype(int),
                             "full_date": days.strftime("%Y-%m-%d"),
                             "year_num": days.year,
                             "month_num": days.month,
                             "month_key": days.strftime("%Y%m").astype(int)})

    fact = pd.DataFrame({
        "invoice_no": df["invoice_no"],
        "customer_id": df["customer_id"],
        "stock_code": df["stock_code"],
        "country_name": df["country_name"],
        "date_key": df["day"].str.replace("-", "").astype(int),
        "quantity": df["quantity"],
        "price_gbp": df["price_dec"].astype(str),
        "gross_gbp": df["gross_gbp"].astype(str),
        "fx_rate": df["rate"],
        "fx_rate_date": df["rate_from"],
        "gross_usd": df["gross_usd"].astype(str),
        "is_cancellation": df["is_cancellation"].astype(int),
        "is_writeoff": df["is_writeoff"].astype(int),
        "is_non_product": df["is_non_product"].astype(int),
        "is_free_sample": df["is_free_sample"].astype(int)})

    return [("dim_country", dim_country), ("dim_customer", dim_customer),
            ("dim_product", dim_product), ("dim_date", dim_date),
            ("fact_invoice_line", fact), ("data_quality_issue", issues)]

def save_to_mysql(df, issues):
    engine = create_engine(config.DB_URL)
    create_tables(engine)
    for name, table in make_tables(df, issues):
        table.to_sql(name, engine, if_exists="append", index=False, chunksize=10000)
        print("Loaded", len(table), "rows into", name)
