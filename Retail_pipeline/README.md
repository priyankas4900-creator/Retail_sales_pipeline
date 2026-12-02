# Retail Sales Pipeline

This project reads the Online Retail II sales data, cleans it with 8 rules, loads it into MySQL, and shows the results through a FastAPI service.

## What it does
1. Reads the csv file as text and saves an untouched copy in Data/raw.
2. Cleans the data with rules R1 to R8. Every removed or flagged row is saved in the data_quality_issue table.
3. Loads the data into MySQL tables (a star schema). The tables are deleted and rebuilt on every run, so running it twice does not double the rows.
4. FastAPI reads from MySQL. The adding up is done in SQL.

## Folders
- Data: the csv, the 3 reference files (in the folder "refrence"), and raw
- pipeline: config.py, rules.py, load.py, run.py
- sql: schema.sql (the CREATE TABLE statements)
- Api: main.py (the API)
- test: test_rules.py

## Setup
1. Install Python and MySQL Server, and start MySQL.
2. Install the libraries:

    pip install pandas pymysql sqlalchemy cryptography fastapi uvicorn pytest requests

3. Create an empty database in MySQL:

    CREATE DATABASE retail;

4. Open pipeline/config.py and put your MySQL password in DB_URL (replace YOUR_PASSWORD). Check that CSV_FILE points to your csv.

## Run the pipeline
From the main folder:

    python -m pipeline.run

It prints the numbers for each rule and then "Pipeline finished". Loading about one million rows takes a few minutes. In a Jupyter notebook I used %run -m pipeline.run.

## Run the tests

    python -m pytest test

There are 2 tests. One is for R2 (an invoice starting with C is a cancellation, a negative quantity on a normal invoice is not). One is for R7 (a weekend uses Friday's rate and no rows are lost).

## Start the API

    python -m uvicorn Api.main:app --port 8000

Then open http://127.0.0.1:8000/docs to try the endpoints. My folder is called Api with a capital A, so the command uses Api.main:app.

Endpoints:
- GET /health : OK and whether the database works
- GET /customers/{customer_id}/summary : country, region, first and last order date, number of invoices, total spend in GBP and USD
- GET /products/top?month=YYYYMM&limit=10 : best-selling products of that month by USD revenue
- GET /kpis/monthly?start=YYYYMM&end=YYYYMM&region= : invoices, units sold and revenue per month (region is optional)
- GET /data-quality/summary : number of issues for each rule

An unknown customer gives 404. A badly written month, or a limit above 100, gives 422.

Example commands:

    curl "http://127.0.0.1:8000/health"
    curl "http://127.0.0.1:8000/customers/12346/summary"
    curl "http://127.0.0.1:8000/products/top?month=201103&limit=5"
    curl "http://127.0.0.1:8000/kpis/monthly?start=201012&end=201103"
    curl "http://127.0.0.1:8000/data-quality/summary"

## Tables
- Lookup tables: dim_customer, dim_product, dim_country, dim_date
- Main table: fact_invoice_line (one row for each invoice line)
- Log table: data_quality_issue (every removed or flagged row)

Money is DECIMAL, dates are DATE, every table has a primary key, and I added indexes on month, invoice number and rule code.

## Problems I had and how I fixed them
- The csv is cut at 1,048,575 rows. I wrote this in ASSUMPTIONS.md.
- The dates are day-month-year. I read them with the format %d-%m-%Y %H:%M so the months are right.
- A normal join with the FX file would lose the weekend rows. I made a rate for every day instead and checked the row counts.
- MySQL gave a duplicate key error because "47503J" and "47503J " (with a space) are the same code. I strip spaces from stock codes now.
- When I ran the pipeline twice in the same notebook, the data_quality_issue table doubled. The problem list stayed in memory. I now clear it at the start of every run.
- On Windows the space in the Anaconda path broke a notebook command. I used %run -m instead.
- My folder is called Api with a capital A, so the import has to use Api.main:app.

## Use of AI
I used an AI assistant (Claude) to help me plan the project, write the code and understand it. I ran everything myself, fixed the errors listed above, and I can explain the code.

## What I would do next
- Use the full Excel file with both sheets.
- Log the R3 and R7 rows too.
- Send money as text in the API, not as numbers.
- Add more tests (R4, R5, R8 and the API).
