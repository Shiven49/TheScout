-- Enable pgvector and create the players table with HNSW index.
-- Applied by Flyway on backend startup.

CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS players (
    id              BIGSERIAL PRIMARY KEY,
    name            VARCHAR(255) NOT NULL,
    club            VARCHAR(255),
    position        VARCHAR(50),
    age             INTEGER,
    market_value    NUMERIC(15, 2),
    annual_wage     NUMERIC(15, 2),
    embedding       vector(50)
);

-- HNSW index for O(log n) cosine-similarity search
CREATE INDEX IF NOT EXISTS players_embedding_hnsw_idx
    ON players USING hnsw (embedding vector_cosine_ops);
