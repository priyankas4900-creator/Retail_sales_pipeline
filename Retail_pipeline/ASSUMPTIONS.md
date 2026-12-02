# Assumptions

## The data file
The file I used is one csv with 1,048,575 rows. That is the Excel row limit, so the file is cut short. It ends on 2011-12-04, but the full data goes to about 2011-12-09. So my totals are a little lower than the full data would give.

The dates in the csv are day-month-year, so I read them that way.

I read everything as plain text first and saved an untouched copy in Data/raw/raw_copy.csv.

## Rules
R1: A row is a duplicate if all 8 columns are the same. I keep the first one and remove the rest. The removed rows are logged.

R2: An invoice starting with C is a cancellation. A negative quantity on a normal invoice is a write-off. I flag both and count them separately. I do not delete either.

R3: A blank customer ID becomes customer 0. The rows are kept. Customer 0 is not counted as a customer, and the API gives 404 for it.

R4: I make the stock codes upper case and match them with non_product_codes.csv. Matching rows are kept, flagged and left out of revenue. Only codes in that list are treated as non-products.

R5: A negative price is a mistake, so the row is rejected and logged. A zero price is a free sample, so the row is kept and flagged but not counted as revenue.

R6: gross = quantity x price. I used Decimal because float is not exact for money. I round to 2 places only at the end.

R7: The rate file has no weekends. So I made a rate for every day by copying the last rate forward. A weekend uses Friday's rate, never a later one. A rate on the same day counts as the most recent. I save the rate and the date it came from. I checked the row count before and after the join.

R8: I used country_region.csv. Two values map to Unknown (Unspecified and European Community). I kept them as Unknown.

## My own choices
- Revenue means real product lines (not R4) with a price above 0. Cancellations are negative, so they reduce revenue.
- The number of invoices does not count cancellation invoices.
- The customer summary leaves out cancelled lines.
- A customer's country is the last country they appear with in the file. 13 customers have more than one country.
- A product's description is the first one found for that stock code. For example 85099B has two names in the data, and the database shows JUMBO BAG RED WHITE SPOTTY.
- Stock codes are stripped of spaces and made upper case. One code, "47503J " had a space at the end, and MySQL saw it as the same as "47503J". This did not change any rule count.
- I log every row for R1, R2, R4, R5 and R8. I do not log R3 rows (228,826) or R7 rows that used an earlier rate (132,352) one by one, because that is too many. They are counted in RESULTS.md.
- In the API the month is YYYYMM, and limit can be 1 to 100 (default 10).

## Things in the brief that did not match
- For /kpis/monthly, start is YYYYMM but end is YYYY-MM. I used YYYYMM for both.
- There are only 5 negative prices. All are "Adjust bad debt" lines on invoices starting with A.
- One cancellation line has a positive quantity. I still treat it as a cancellation because of the C.
- 27 rows are both non-product and zero price. They are flagged under R4 and R5.

## Mistakes I made and what I changed
- The data_quality_issue log doubled when I ran the pipeline twice in the same notebook (R1 showed 68,300 instead of 34,150). The problem list stayed in memory between runs. I fixed it by clearing the list at the start of every run. The revenue numbers were never wrong, because the tables are rebuilt each run.
- MySQL gave a duplicate key error on the product code "47503J ". I fixed it by stripping spaces.
- I first put schema.sql in the pipeline folder instead of the sql folder, and the notebook ended up inside the pipeline folder. I moved both back.
- A space in the Anaconda path broke a notebook shell command. I used %run -m instead.
- My folder is called Api with a capital A, so the start command uses Api.main:app.

## What I would change with more time
- Use the full Excel file with both sheets instead of the cut csv.
- Log the R3 and R7 rows too.
- The API sends money as normal JSON numbers. The database keeps exact DECIMAL, but it would be better to send money as text so no rounding can happen.
- Add more tests. I only wrote tests for R2 and R7.
- Add a requirements.txt file.
