-- Clubs are first-class entities: they own the tactical profile that feeds
-- Tower 2 (club tower) and drive the UI cascade + same-club exclusion.

CREATE TABLE IF NOT EXISTS clubs (
    id              BIGSERIAL PRIMARY KEY,
    name            VARCHAR(255) UNIQUE NOT NULL,
    manager_name    VARCHAR(255),
    country         VARCHAR(100) NOT NULL,
    league          VARCHAR(100) NOT NULL,
    division        INTEGER DEFAULT 1,          -- 1 = top flight (current scope)
    formation       VARCHAR(10),                -- e.g. '4-3-3' — renders the pitch picker
    tactics         JSONB NOT NULL              -- 18 tactical inputs (SCHEMA.md §2)
);

-- Player-side filter/display columns.
-- country/league are the player's *league* location (not nationality), kept
-- denormalized so display + optional filters don't need a join.
ALTER TABLE players
    ADD COLUMN IF NOT EXISTS club_id BIGINT REFERENCES clubs(id),
    ADD COLUMN IF NOT EXISTS country VARCHAR(100),
    ADD COLUMN IF NOT EXISTS league VARCHAR(100),
    ADD COLUMN IF NOT EXISTS division INTEGER DEFAULT 1,
    ADD COLUMN IF NOT EXISTS position_code VARCHAR(4);  -- GK/RB/CB/LB/DM/CM/AM/RW/LW/ST...

CREATE INDEX IF NOT EXISTS players_position_code_idx ON players (position_code);
CREATE INDEX IF NOT EXISTS players_club_idx ON players (club_id);
CREATE INDEX IF NOT EXISTS clubs_country_league_idx ON clubs (country, league);
