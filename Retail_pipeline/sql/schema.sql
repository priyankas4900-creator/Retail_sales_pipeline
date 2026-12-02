SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS data_quality_issue;
DROP TABLE IF EXISTS fact_invoice_line;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_country;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE dim_country (
  country_name VARCHAR(60) PRIMARY KEY,
  region       VARCHAR(60) NOT NULL
);

CREATE TABLE dim_customer (
  customer_id  INT PRIMARY KEY,
  country_name VARCHAR(60) NOT NULL,
  FOREIGN KEY (country_name) REFERENCES dim_country (country_name)
);

CREATE TABLE dim_product (
  stock_code  VARCHAR(40) PRIMARY KEY,
  description VARCHAR(255)
);

CREATE TABLE dim_date (
  date_key  INT PRIMARY KEY,
  full_date DATE NOT NULL,
  year_num  INT NOT NULL,
  month_num INT NOT NULL,
  month_key INT NOT NULL,
  INDEX idx_month_key (month_key)
);

CREATE TABLE fact_invoice_line (
  line_id         BIGINT AUTO_INCREMENT PRIMARY KEY,
  invoice_no      VARCHAR(20) NOT NULL,
  customer_id     INT NOT NULL,
  stock_code      VARCHAR(40) NOT NULL,
  country_name    VARCHAR(60) NOT NULL,
  date_key        INT NOT NULL,
  quantity        INT NOT NULL,
  price_gbp       DECIMAL(12,4) NOT NULL,
  gross_gbp       DECIMAL(14,2) NOT NULL,
  fx_rate         DECIMAL(10,6) NOT NULL,
  fx_rate_date    DATE NOT NULL,
  gross_usd       DECIMAL(16,2) NOT NULL,
  is_cancellation TINYINT NOT NULL,
  is_writeoff     TINYINT NOT NULL,
  is_non_product  TINYINT NOT NULL,
  is_free_sample  TINYINT NOT NULL,
  INDEX idx_invoice (invoice_no),
  FOREIGN KEY (customer_id)  REFERENCES dim_customer (customer_id),
  FOREIGN KEY (stock_code)   REFERENCES dim_product (stock_code),
  FOREIGN KEY (country_name) REFERENCES dim_country (country_name),
  FOREIGN KEY (date_key)     REFERENCES dim_date (date_key)
);

CREATE TABLE data_quality_issue (
  issue_id   BIGINT AUTO_INCREMENT PRIMARY KEY,
  rule_code  VARCHAR(5) NOT NULL,
  source_row INT,
  invoice_no VARCHAR(20),
  problem    VARCHAR(255) NOT NULL,
  INDEX idx_rule (rule_code)
);
