CREATE SCHEMA IF NOT EXISTS lakehouse.bronze;

DROP TABLE IF EXISTS lakehouse.bronze.lineitem;
DROP TABLE IF EXISTS lakehouse.bronze.orders;
DROP TABLE IF EXISTS lakehouse.bronze.customer;
DROP TABLE IF EXISTS lakehouse.bronze.nation;

CREATE TABLE lakehouse.bronze.customer
WITH (format = 'PARQUET', compression_codec = '{codec}') AS
SELECT custkey, name, nationkey, acctbal, address, phone, comment
FROM tpch.sf1.customer;

CREATE TABLE lakehouse.bronze.orders
WITH (format = 'PARQUET', compression_codec = '{codec}') AS
SELECT orderkey, custkey, orderdate
FROM tpch.sf1.orders;

CREATE TABLE lakehouse.bronze.lineitem
WITH (format = 'PARQUET', compression_codec = '{codec}') AS
SELECT orderkey, extendedprice, discount, returnflag
FROM tpch.sf1.lineitem;

CREATE TABLE lakehouse.bronze.nation
WITH (format = 'PARQUET', compression_codec = '{codec}') AS
SELECT nationkey, name
FROM tpch.sf1.nation;
