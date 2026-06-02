-- Add qr_code to customers
ALTER TABLE customers ADD COLUMN IF NOT EXISTS qr_code varchar(128);
CREATE UNIQUE INDEX IF NOT EXISTS ix_customers_qr_code ON customers(qr_code);
