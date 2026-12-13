CREATE SCHEMA IF NOT EXISTS lakehouse.silver;

DROP TABLE IF EXISTS lakehouse.silver.returned_items;
DROP TABLE IF EXISTS lakehouse.silver.customers;

CREATE TABLE lakehouse.silver.customers
WITH (format = 'PARQUET', compression_codec = 'ZSTD') AS
SELECT c.custkey, c.name, c.acctbal, n.name AS nation,
       c.address, c.phone, c.comment
FROM lakehouse.bronze.customer AS c
JOIN lakehouse.bronze.nation AS n ON c.nationkey = n.nationkey;

CREATE TABLE lakehouse.silver.returned_items
WITH (format = 'PARQUET', compression_codec = 'ZSTD') AS
SELECT o.custkey,
       l.extendedprice * (1 - l.discount) AS line_revenue
FROM lakehouse.bronze.orders AS o
JOIN lakehouse.bronze.lineitem AS l ON o.orderkey = l.orderkey
WHERE o.orderdate >= DATE '1993-10-01'
  AND o.orderdate < DATE '1994-01-01'
  AND l.returnflag = 'R';
