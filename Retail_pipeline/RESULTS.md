# Results

These numbers are for my csv file (1,048,575 rows, ending on 2011-12-04). See ASSUMPTIONS.md.

## Rules
- Rows read in total: 1,048,575
- Duplicates removed (R1): 34,150
- Cancellation lines (R2): 18,872
- Negative quantity but not a cancellation (R2): 3,373
- Non-product rows (R4): 5,607
- Negative prices rejected (R5): 5
- Zero prices, kept but not counted as revenue (R5): 5,978
- Distinct customers, not counting customer 0: 5,924

## Other counts
- Rows without a customer ID (R3): 228,826
- Rows that used an earlier day's FX rate (R7): 132,352
- Rows with an Unknown country (R8): 813

## Row check
1,048,575 rows read - 34,150 duplicates - 5 negative prices = 1,014,420 rows in the fact table. The FX join kept 1,014,420 rows before and after.

## Revenue
- Whole period: GBP 18,609,243.27 and USD 29,381,903.54
- December 2010: GBP 758,167.09 and USD 1,188,443.41

## Top 5 products by USD revenue, March 2011
1. 22423 REGENCY CAKESTAND 3 TIER: 27,179.01
2. 85099B JUMBO BAG RED WHITE SPOTTY: 16,316.74
3. 47566 PARTY BUNTING: 14,675.38
4. 85099F JUMBO BAG STRAWBERRY: 9,431.91
5. 85123A WHITE HANGING HEART T-LIGHT HOLDER: 8,958.84

## Data-quality issues for each rule
- R1: 34,150
- R2: 22,245 (18,872 cancellations and 3,373 write-offs)
- R4: 5,607
- R5: 5,983 (5 negative prices and 5,978 zero prices)
- R8: 813
- Total: 68,798

## Running it twice
I ran the pipeline two times and counted the rows in MySQL after the second run. The first time I did this, the data_quality_issue table had double the rows (R1 was 68,300). The cause was the problem list staying in memory in the notebook. I fixed it, ran the pipeline twice again, and the counts were:
- dim_country: 42
- dim_customer: 5,925 (5,924 customers and customer 0)
- dim_product: 5,130
- dim_date: 734
- fact_invoice_line: 1,014,420
- data_quality_issue: 68,798
