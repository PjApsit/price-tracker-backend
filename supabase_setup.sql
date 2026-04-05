-- ══════════════════════════════════════════════════════
-- Run this in Supabase → SQL Editor → New Query
-- ══════════════════════════════════════════════════════

-- Create the price_history table
CREATE TABLE IF NOT EXISTS price_history (
  id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  product_name  TEXT        NOT NULL,
  price         NUMERIC     NOT NULL,
  source        TEXT        NOT NULL,
  rating        TEXT,
  availability  TEXT,
  searched_at   TIMESTAMPTZ DEFAULT NOW()
);

-- Allow public read/write (for this project - no auth needed)
ALTER TABLE price_history ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Allow public insert" ON price_history
  FOR INSERT TO anon WITH CHECK (true);

CREATE POLICY "Allow public select" ON price_history
  FOR SELECT TO anon USING (true);

-- Optional: index for faster search by product name
CREATE INDEX IF NOT EXISTS idx_product_name ON price_history (product_name);
