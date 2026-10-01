# Architecture Overview: The Scout

This document outlines the system architecture, data flow, and technical design decisions for **The Scout**. The system is designed as a synchronous, cache-optimized microservice architecture that separates I/O-bound financial business logic from CPU-bound machine learning inference.

---

## 1. System Context & Topography

The platform uses a hybrid Java and Python stack. Spring Boot acts as the secure orchestration layer, handling deterministic financial rules and caching, while a decoupled Python service handles high-dimensional vector math.

```mermaid
graph TD
    Client[Next.js Client]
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

### 2.1. Presentation Layer (React / Next.js)
*   **State Management:** `Zustand` manages the 70+ interconnected UI state variables (tactical sliders, boolean traits, budget limits) without React Context re-render penalties.
*   **Data Hydration:** Client-side fetching via React Query for responsive, non-blocking UI updates during heavy ML inference.

### 2.2. Orchestration & Business Logic (Java Spring Boot)
*   **Role:** The system's central nervous system. It validates payloads, calculates financial viability, and routes traffic.
*   **Financial Engine:** Uses `BigDecimal` for Total Cost of Ownership (TCO) calculations (Amortization + Wages) to prevent floating-point drift in multi-million Euro transactions.
*   **Active Caching:** Implements Spring `@Cacheable`. User payloads are hashed into Redis keys (e.g., `req:press0.8:line0.6:budg40M`). Identical queries bypass the Python service entirely, dropping response times from ~800ms to < 50ms.
*   **Data Access:** Built on Spring Data JPA, utilizing the `hibernate-vector` extension to map PostgreSQL 50-dimensional float arrays directly to Java Entities.

### 2.3. Inference Engine (Python FastAPI)
*   **Role:** Dedicated compute layer for Machine Learning operations.
*   **Model:** A Two-Tower architecture (PyTorch/XGBoost) that compresses 25+ coach tactical inputs into an "Ideal Target Vector."
*   **Categorization:** Processes the raw nearest-neighbor results and applies business rules to bucket players into three strict archetypes: *Immediate Starter*, *Moneyball Arbitrage*, and *Developmental Upside*.

### 2.4. Persistence Layer (PostgreSQL + pgvector)
*   **Role:** Primary datastore for relational metadata and vector embeddings.
*   **Indexing:** Utilizes Hierarchical Navigable Small World (HNSW) indexing on the `vector(50)` column to achieve $O(\log n)$ similarity search speeds across the player database.

---

## 3. Request Lifecycle (Data Flow)

When a user clicks **"Run Scout"**, the following deterministic flow executes:

1.  **Ingestion:** The Next.js client posts a JSON payload containing financial constraints (e.g., €40M budget) and tactical preferences (e.g., High Line, Gegenpress).
2.  **Financial Validation:** Spring Boot calculates the maximum allowable TCO. If the requested constraints mathematically violate club rules, the request is rejected with a `422 Unprocessable Entity` before hitting the database.
3.  **Cache Resolution:** Spring Boot checks Redis. If a cache miss occurs, the sanitized payload is forwarded to the Python service via a synchronous `WebClient` call.
4.  **Vector Generation:** Python loads the ML model weights and generates a 50-float target vector representing the perfect tactical fit.
5.  **Similarity Search:** Python queries PostgreSQL using the `<=>` (cosine distance) operator, fetching the 50 closest vectors that *also* pass the Spring Boot financial filters.
6.  **Archetype Sorting:** Python buckets the 50 players into the 3 UI categories, drops the heavy float arrays, and returns lightweight Player IDs and Synergy Scores back to Java.
7.  **Hydration:** Spring Boot fetches the full relational metadata (names, photos, club crests) from PostgreSQL using the returned IDs, caches the final DTO in Redis, and returns it to the client.

---

## 4. Key Design Decisions

| Decision | Justification |
| :--- | :--- |
| **Separating Java and Python** | Forces strict separation of concerns. Java handles business logic and enterprise security perfectly; Python is the undisputed standard for ML ecosystem libraries (PyTorch/Pandas). |
| **Active Cache-Aside** | ML inference is CPU-bound and expensive. Caching deterministic tactical queries prevents compute bottlenecking during concurrent user sessions. |
| **HNSW over IVFFlat** | We prioritized search latency over memory usage. HNSW builds a multi-layered graph that drastically reduces query times compared to traditional inverted file indexes. |
| **Synchronous HTTP over Queues** | For the MVP scope, direct Spring `WebClient` REST calls reduce infrastructure overhead (no RabbitMQ required) while the active Redis cache absorbs traffic spikes. |