-- Initial schema for Grub Reward Hub
-- Requires pgcrypto for gen_random_uuid()
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Tenants
CREATE TABLE tenants (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name varchar(255) NOT NULL,
  domain varchar(255) UNIQUE,
  billing_email varchar(255),
  created_at timestamptz DEFAULT now(),
  is_active boolean DEFAULT true
);

-- Subscriptions
CREATE TABLE subscriptions (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id uuid NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
  plan varchar(100) NOT NULL,
  status varchar(50) NOT NULL DEFAULT 'active',
  starts_at timestamptz DEFAULT now(),
  ends_at timestamptz,
  metadata jsonb DEFAULT '{}'
);

-- Users
CREATE TABLE users (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id uuid REFERENCES tenants(id),
  email varchar(255) NOT NULL,
  phone varchar(32),
  full_name varchar(255),
  hashed_password varchar(512),
  role varchar(50) NOT NULL DEFAULT 'customer',
  is_active boolean DEFAULT true,
  created_at timestamptz DEFAULT now()
);
CREATE UNIQUE INDEX uq_user_tenant_email ON users(tenant_id, email);

-- Merchants
CREATE TABLE merchants (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id uuid NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
  name varchar(255) NOT NULL,
  slug varchar(255) NOT NULL,
  logo_url varchar(1024),
  config jsonb DEFAULT '{}',
  created_at timestamptz DEFAULT now()
);

CREATE INDEX ix_merchants_slug ON merchants(slug);

-- Staff
CREATE TABLE staff (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  merchant_id uuid NOT NULL REFERENCES merchants(id) ON DELETE CASCADE,
  user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  role varchar(50) DEFAULT 'staff',
  is_active boolean DEFAULT true,
  created_at timestamptz DEFAULT now()
);

-- Customers
CREATE TABLE customers (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  merchant_id uuid NOT NULL REFERENCES merchants(id) ON DELETE CASCADE,
  customer_code varchar(64) NOT NULL UNIQUE,
  full_name varchar(255),
  phone varchar(32),
  email varchar(255),
  birthday timestamptz,
  gender varchar(32),
  metadata jsonb DEFAULT '{}',
  created_at timestamptz DEFAULT now()
);
CREATE INDEX ix_customers_phone ON customers(phone);

-- Customer profiles
CREATE TABLE customer_profiles (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  customer_id uuid NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
  preferred_food_category varchar(255),
  extra jsonb DEFAULT '{}',
  created_at timestamptz DEFAULT now()
);

-- Visits
CREATE TABLE visits (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  merchant_id uuid NOT NULL REFERENCES merchants(id) ON DELETE CASCADE,
  customer_id uuid REFERENCES customers(id),
  staff_id uuid REFERENCES staff(id),
  qr_code_id varchar(128),
  amount integer,
  created_at timestamptz DEFAULT now()
);
CREATE INDEX ix_visits_merchant_created ON visits(merchant_id, created_at);

-- Transactions
CREATE TABLE transactions (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  visit_id uuid REFERENCES visits(id),
  merchant_id uuid NOT NULL REFERENCES merchants(id) ON DELETE CASCADE,
  amount integer NOT NULL,
  currency varchar(8) DEFAULT 'INR',
  metadata jsonb DEFAULT '{}',
  created_at timestamptz DEFAULT now()
);

-- Loyalty points ledger
CREATE TABLE loyalty_points (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  customer_id uuid NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
  merchant_id uuid NOT NULL REFERENCES merchants(id) ON DELETE CASCADE,
  points integer NOT NULL,
  reason varchar(255),
  metadata jsonb DEFAULT '{}',
  created_at timestamptz DEFAULT now()
);
CREATE INDEX ix_loyalty_customer_merchant ON loyalty_points(customer_id, merchant_id);

-- Rewards
CREATE TABLE rewards (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  merchant_id uuid NOT NULL REFERENCES merchants(id) ON DELETE CASCADE,
  title varchar(255) NOT NULL,
  description text,
  points_required integer NOT NULL,
  available boolean DEFAULT true,
  metadata jsonb DEFAULT '{}',
  created_at timestamptz DEFAULT now()
);

-- Reward redemptions
CREATE TABLE reward_redemptions (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  reward_id uuid NOT NULL REFERENCES rewards(id) ON DELETE CASCADE,
  customer_id uuid NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
  merchant_id uuid NOT NULL REFERENCES merchants(id) ON DELETE CASCADE,
  staff_id uuid REFERENCES staff(id),
  status varchar(50) DEFAULT 'pending',
  created_at timestamptz DEFAULT now()
);

-- Campaigns
CREATE TABLE campaigns (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  merchant_id uuid NOT NULL REFERENCES merchants(id) ON DELETE CASCADE,
  name varchar(255) NOT NULL,
  type varchar(50) NOT NULL,
  payload jsonb DEFAULT '{}',
  starts_at timestamptz,
  ends_at timestamptz,
  created_at timestamptz DEFAULT now()
);

-- Referrals
CREATE TABLE referrals (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  merchant_id uuid NOT NULL REFERENCES merchants(id) ON DELETE CASCADE,
  referrer_customer_id uuid NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
  referred_customer_id uuid REFERENCES customers(id),
  code varchar(128) NOT NULL,
  created_at timestamptz DEFAULT now()
);
CREATE INDEX ix_referrals_code ON referrals(code);

-- Notifications
CREATE TABLE notifications (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  merchant_id uuid REFERENCES merchants(id),
  customer_id uuid REFERENCES customers(id),
  channel varchar(50) NOT NULL,
  payload jsonb DEFAULT '{}',
  delivered boolean DEFAULT false,
  created_at timestamptz DEFAULT now()
);

-- Audit logs
CREATE TABLE audit_logs (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  actor_id uuid,
  actor_type varchar(50),
  action varchar(255) NOT NULL,
  object_type varchar(100),
  object_id varchar(255),
  metadata jsonb DEFAULT '{}',
  created_at timestamptz DEFAULT now()
);
