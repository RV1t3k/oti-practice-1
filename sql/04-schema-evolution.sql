ALTER TABLE lakehouse.silver.customers ADD COLUMN note VARCHAR;
ALTER TABLE lakehouse.silver.customers RENAME COLUMN note TO customer_note;
SELECT count(*) AS total_rows, count(customer_note) AS non_null_notes
FROM lakehouse.silver.customers;
