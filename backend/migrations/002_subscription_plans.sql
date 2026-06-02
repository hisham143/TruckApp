-- Add subscription_plans table and link subscriptions to plans
CREATE TABLE subscription_plans (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name varchar(100) NOT NULL,
  price_inr integer NOT NULL,
  duration_months integer NOT NULL DEFAULT 1,
  features jsonb DEFAULT '{}',
  created_at timestamptz DEFAULT now()
);

ALTER TABLE subscriptions ADD COLUMN IF NOT EXISTS plan_id uuid REFERENCES subscription_plans(id);
