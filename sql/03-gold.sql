CREATE SCHEMA IF NOT EXISTS lakehouse.gold;

DROP TABLE IF EXISTS lakehouse.gold.returned_customers;

CREATE TABLE lakehouse.gold.returned_customers
WITH (format = 'PARQUET', compression_codec = 'ZSTD') AS
SELECT c.custkey, c.name, sum(r.line_revenue) AS revenue,
       c.acctbal, c.nation, c.address, c.phone, c.comment
FROM lakehouse.silver.customers AS c
JOIN lakehouse.silver.returned_items AS r ON c.custkey = r.custkey
GROUP BY c.custkey, c.name, c.acctbal, c.nation, c.address, c.phone, c.comment
ORDER BY revenue DESC
LIMIT 20;
