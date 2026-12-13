SELECT custkey, name, nationkey, acctbal
FROM lakehouse.bronze.customer
ORDER BY custkey
LIMIT 10;
