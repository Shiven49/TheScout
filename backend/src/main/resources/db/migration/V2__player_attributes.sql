-- Adds the attribute payload + constraint columns the ML pipeline needs.
-- `attributes` holds all normalized ratings (see SCHEMA.md); the scalar columns
-- exist because they are filtered on or read by business logic, not embedded.

ALTER TABLE players
    ADD COLUMN IF NOT EXISTS attributes JSONB,               -- all player attributes (SCHEMA.md §1.2)
    ADD COLUMN IF NOT EXISTS nationality_non_eu BOOLEAN DEFAULT false,  -- non_eu_slots filter
    ADD COLUMN IF NOT EXISTS contract_years_remaining INTEGER,          -- TCO amortization
    ADD COLUMN IF NOT EXISTS salary_expectation NUMERIC(15, 2),         -- wage_cap_limit filter
    ADD COLUMN IF NOT EXISTS potential_ability FLOAT,                   -- Upside archetype input
    ADD COLUMN IF NOT EXISTS weak_foot FLOAT,                           -- weak-foot quality 0-1
    ADD COLUMN IF NOT EXISTS consistency FLOAT,                         -- reliability rating 0-1
    ADD COLUMN IF NOT EXISTS minutes_played_last_season INTEGER,        -- sample-size weighting
    ADD COLUMN IF NOT EXISTS fouls_committed_p90 FLOAT,
    ADD COLUMN IF NOT EXISTS key_passes_p90 FLOAT;

-- Fast JSONB attribute lookups during indexing/reporting
CREATE INDEX IF NOT EXISTS players_attributes_gin_idx ON players USING gin (attributes);
