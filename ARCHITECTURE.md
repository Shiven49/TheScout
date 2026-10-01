# Architecture Overview: The Scout

This document outlines the system architecture, data flow, and technical design decisions for **The Scout**. The system is designed as a synchronous, cache-optimized microservice architecture that separates I/O-bound financial business logic from CPU-bound machine learning inference.

---

## 1. System Context & Topography

The platform uses a hybrid Java and Python stack. Spring Boot acts as the secure orchestration layer, handling deterministic financial rules and caching, while a decoupled Python service handles high-dimensional vector math.

```mermaid
graph TD
    Client[React Client]
    Gateway[Spring Boot API Gateway]
    Cache[(Redis Cache)]
    ML[Python FastAPI Service]
    DB[(PostgreSQL + pgvector)]

    Client -- "1. HTTP POST (Tactics + Budget)" --> Gateway
    Gateway -- "2. Hash Check" --> Cache
    Cache -. "3a. Cache Hit (Player IDs)" .-> Gateway
    Gateway -- "3b. Cache Miss (Sync WebClient)" --> ML
    ML -- "4. Target Vector (<=>)" --> DB
    DB -- "5. Top 50 Nearest Neighbors" --> ML
    ML -- "6. Categorize Archetypes" --> Gateway
    Gateway -- "7. JSON Response" --> Client
```

---

## 2. Component Architecture

### 2.1. Presentation Layer (React + Vite / TypeScript)
*   **Interaction Model:** Single screen — cascading Country → League → Club selects, a formation-aware SVG pitch picker for position selection, budget slider, and a three-bucket results grid. Users never edit tactics; style is inherited from the selected club.
*   **State Management:** `Zustand` manages the selection state (cascade + position + constraints) without React Context re-render penalties.
*   **Data Hydration:** Client-side fetching via TanStack Query — club list cached indefinitely, scouting runs as a mutation.
*   **Organization:** Feature-based modules under `frontend/src/features/` (`club`, `tactics` (pitch picker), `budget`, `recommendations`).

### 2.2. Orchestration & Business Logic (Java Spring Boot)
*   **Role:** The system's central nervous system. It validates payloads, calculates financial viability, and routes traffic.
*   **Financial Engine:** Uses `BigDecimal` for Total Cost of Ownership (TCO) calculations (Amortization + Wages) to prevent floating-point drift in multi-million Euro transactions.
*   **Active Caching:** Implements Spring `@Cacheable` backed by Redis. User payloads are hashed into Redis keys (e.g., `req:press0.8:line0.6:budg40M`). Identical queries bypass the Python service entirely, dropping response times from ~800ms to < 50ms.
*   **Data Access:** Built on Spring Data JPA, utilizing the `hibernate-vector` extension to map PostgreSQL 50-dimensional float arrays directly to Java Entities.
*   **Schema Management:** Flyway migrations in `src/main/resources/db/migration` own all DDL (pgvector extension, tables, HNSW index) — the database container carries no init scripts.

### 2.3. Inference Engine (Python FastAPI)
*   **Role:** Dedicated compute layer for Machine Learning operations. Stateless — Java resolves club data and passes a fully-formed profile.
*   **Model:** A Two-Tower architecture (PyTorch). **Tower 1 (Player tower)** encodes 50 player attributes. **Tower 2 (Club tower)** encodes the full club profile — 18 tactical inputs *plus* learned embeddings for club identity, country, league, and division — so the model can capture "club X historically fits player type Y," not just raw tactic similarity. Until trained weights exist, a deterministic baseline projection (`services/baseline.py`) produces embeddings so the pipeline runs end-to-end.
*   **Categorization:** Processes the raw nearest-neighbor results and applies business rules to bucket players into three strict archetypes: *Immediate Starter*, *Moneyball Arbitrage*, and *Developmental Upside*.

### 2.4. Persistence Layer (PostgreSQL + pgvector)
*   **Role:** Primary datastore for relational metadata and vector embeddings.
*   **Indexing:** Utilizes Hierarchical Navigable Small World (HNSW) indexing on the `vector(50)` column to achieve $O(\log n)$ similarity search speeds across the player database.
*   **Attributes:** All 50 normalized player attributes are stored in a `players.attributes` JSONB column (spec: SCHEMA.md); only fields that are filtered or read by business logic get real columns.
*   **Query Pattern:** Similarity search is a single `<=>` cosine-distance query returning 50 neighbors — hydration of full metadata uses `WHERE id IN (:ids)` batch fetches, avoiding N+1 entirely.

---

## 3. Request Lifecycle (Data Flow)

When a user clicks **"Run Scout"**, the following deterministic flow executes:

1.  **Ingestion:** The React client posts `{clubId, positionCode, constraints}` — the user picked their club via the cascade and a position on the club's formation pitch. Tactical preferences are never client input.
2.  **Club Resolution:** Spring Boot loads the `clubs` row (tactics JSONB, country, league, division) and builds the ML payload — including `exclude_club_id` so the user's own players are never recommended.
3.  **Cache Resolution:** Spring Boot checks Redis (`@Cacheable` on a deterministic request key). On a miss, the payload is forwarded to Python via synchronous `WebClient`.
4.  **Vector Generation:** Python's Club Tower encodes the club profile (tactics + identity embeddings) into a 50-float target vector representing the perfect fit.
5.  **Similarity Search:** Python queries PostgreSQL using `<=>` (cosine distance), fetching the 50 closest vectors that pass position, age, wage, budget, non-EU, and same-club exclusion filters. Search spans all leagues — Country/League selects only identify the user's club.
6.  **Archetype Sorting:** Python buckets the 50 players into the 3 UI categories, drops the heavy float arrays, and returns lightweight Player IDs and Synergy Scores back to Java.
7.  **Hydration:** Spring Boot fetches the full relational metadata (names, photos, club crests) from PostgreSQL using the returned IDs in a single batch query, caches the final DTO in Redis, and returns it to the client.

---

## 4. Key Design Decisions

| Decision | Justification |
| :--- | :--- |
| **Separating Java and Python** | Forces strict separation of concerns. Java handles business logic and enterprise security perfectly; Python is the undisputed standard for ML ecosystem libraries (PyTorch/Pandas). |
| **Active Cache-Aside** | ML inference is CPU-bound and expensive. Caching deterministic tactical queries prevents compute bottlenecking during concurrent user sessions. |
| **HNSW over IVFFlat** | We prioritized search latency over memory usage. HNSW builds a multi-layered graph that drastically reduces query times compared to traditional inverted file indexes. |
| **Synchronous HTTP over Queues** | For the MVP scope, direct Spring `WebClient` REST calls reduce infrastructure overhead (no RabbitMQ required) while the active Redis cache absorbs traffic spikes. |
| **Flyway over init scripts** | Schema is versioned alongside the code that depends on it. Migrations run on backend startup, keeping the Postgres container stateless and portable. |
| **React+Vite over Next.js** | The client is a pure SPA — no SSR/SEO requirements. Vite gives faster dev startup and a simpler mental model; the backend owns all routing and auth boundaries. |
| **Batch hydration over stored procedures** | Business rules stay in Java/Python where they're testable and versioned. N+1 is prevented via `IN`-clause batch fetches and `JOIN FETCH`, not by moving logic into the database. |
| **Club-owned tactics** | A club's style is its manager's style — asking users to enter 18 tactic sliders duplicated data we already have. Club profiles live in `clubs.tactics` (updated when managers change); Tower 2 also learns club/league/country identity embeddings for richer fit classification. |
| **Global search, local exclusion** | Scouting spans all leagues (the cascade identifies the club, not the search scope); `club_id != :exclude` filters out the user's own players. |
