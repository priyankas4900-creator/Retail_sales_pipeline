import pandas as pd
from decimal import Decimal, ROUND_HALF_UP
from pipeline import config

issues = []   


def log(rows, rule, problem):
    """Remember problem rows: which rule, which csv row, which invoice, what was wrong."""
    issues.append(pd.DataFrame({"rule_code": rule,
                                "source_row": rows["source_row"].values,
                                "invoice_no": rows["invoice_no"].values,
                                "problem": problem}))

def read_raw():
    raw = pd.read_csv(config.CSV_FILE, dtype=str)   
    raw.to_csv(config.RAW_FILE, index=False)        
    raw.columns = ["invoice_no", "stock_code", "description", "quantity",
                   "invoice_date_time", "price", "customer_id", "country"]   
    raw["source_row"] = range(2, len(raw) + 2)      
    print("Rows read:", len(raw))
    return raw

def r1_remove_duplicates(raw):
    columns = ["invoice_no", "stock_code", "description", "quantity",
               "invoice_date_time", "price", "customer_id", "country"]
    is_duplicate = raw.duplicated(subset=columns)   
    print("R1 duplicates removed:", is_duplicate.sum())
    log(raw[is_duplicate], "R1", "exact duplicate removed")
    return raw[~is_duplicate].copy()               

def prepare_columns(df):
    df["quantity"] = df["quantity"].astype(int)
    df["invoice_date_time"] = pd.to_datetime(df["invoice_date_time"], format="%d-%m-%Y %H:%M")
    df["day"] = df["invoice_date_time"].dt.strftime("%Y-%m-%d")  
    df["stock_code"] = df["stock_code"].str.strip().str.upper()               
    return df

def is_cancellation(invoice_no):
    return invoice_no.startswith("C")               

def r2_cancellations(df):
    df["is_cancellation"] = df["invoice_no"].apply(is_cancellation)
    df["is_writeoff"] = (df["quantity"] < 0) & (~df["is_cancellation"])
    print("R2 cancellation lines:", df["is_cancellation"].sum())
    print("R2 negative quantity but NOT a cancellation:", df["is_writeoff"].sum())
    log(df[df["is_cancellation"]], "R2", "cancellation (invoice starts with C)")
    log(df[df["is_writeoff"]], "R2", "write-off (negative quantity, normal invoice)")
    return df

def r3_missing_customers(df):
    df["customer_id"] = df["customer_id"].fillna("0").astype(int)   
    print("R3 rows without customer id:", (df["customer_id"] == 0).sum())
    return df

def r4_non_products(df):
    table = pd.read_csv(config.REF_DIR / "non_product_codes.csv", dtype=str)
    codes = table["stock_code"].str.upper().tolist()    
    df["is_non_product"] = df["stock_code"].isin(codes)
    print("R4 non-product rows:", df["is_non_product"].sum())
    log(df[df["is_non_product"]], "R4", "not a product (postage, fee, adjustment)")
    return df

def r5_odd_prices(df):
    df["price_dec"] = df["price"].map(Decimal)         
    is_negative = df["price_dec"] < 0
    print("R5 negative prices rejected:", is_negative.sum())
    log(df[is_negative], "R5", "negative price - row rejected")
    df = df[~is_negative].copy()                        
    df["is_free_sample"] = df["price_dec"] == 0         
    print("R5 zero prices (free samples):", df["is_free_sample"].sum())
    log(df[df["is_free_sample"]], "R5", "zero price - free sample")
    return df

def round2(number):
    return number.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)   


def r6_line_total(df):
    quantity = df["quantity"].astype(str).map(Decimal)
    df["gross_raw"] = quantity * df["price_dec"]        
    df["gross_gbp"] = df["gross_raw"].map(round2)    
    return df

def fill_weekend_rates(fx):
    """Make one rate for EVERY day. A day with no rate gets the last earlier rate."""
    fx = fx.copy()
    fx["rate_date"] = pd.to_datetime(fx["rate_date"])
    fx["rate_from"] = fx["rate_date"]                   
    fx = fx.set_index("rate_date")[["rate", "rate_from"]]
    fx = fx.reindex(pd.date_range(fx.index.min(), fx.index.max())) 
    fx = fx.ffill()                                    
    fx["day"] = fx.index.strftime("%Y-%m-%d")
    fx["rate_from"] = fx["rate_from"].dt.strftime("%Y-%m-%d")
    return fx.reset_index(drop=True)


def r7_usd(df):
    fx = pd.read_csv(config.REF_DIR / "fx_rates_gbp_usd.csv", dtype=str)
    rates = fill_weekend_rates(fx)
    rows_before = len(df)
    df = df.merge(rates, on="day", how="left")        
    print("R7 rows before and after joining rates:", rows_before, len(df))
    assert df["rate"].notna().all()                     
    df["gross_usd"] = (df["gross_raw"] * df["rate"].map(Decimal)).map(round2)
    return df

def r8_country_region(df):
    table = pd.read_csv(config.REF_DIR / "country_region.csv", dtype=str)
    df = df.merge(table, left_on="country", right_on="country_raw", how="left")
    assert df["country_name"].notna().all()           
    log(df[df["country_name"] == "Unknown"], "R8", "country is Unknown (kept as Unknown)")
    return df

def clean_all(raw):
    issues.clear() 
    df = r1_remove_duplicates(raw)
    df = prepare_columns(df)
    df = r2_cancellations(df)
    df = r3_missing_customers(df)
    df = r4_non_products(df)
    df = r5_odd_prices(df)
    df = r6_line_total(df)
    df = r7_usd(df)
    df = r8_country_region(df)
    print("Distinct customers (not counting 0):", df.loc[df["customer_id"] != 0, "customer_id"].nunique())
    print("Rows kept:", len(df))
    return df
