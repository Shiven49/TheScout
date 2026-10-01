# ⚽ The Scout: Football Recruitment

**An intelligent scouting assistant and financial viability engine.**

Most football recruitment platforms act like simple spreadsheets. When a club needs a striker, they filter by age and budget, ignoring the two most critical factors in a successful real-world transfer: **Tactical Fit** and **True Financial Impact**. 

The Scout acts as a digital Chief Data Officer. It matches a player's exact play style to a manager's tactical system while strictly enforcing the club's financial reality. 

---

## ✨ Core Business Features

### 1. Tactical Synergy Matching
Not every great player fits every system. The Scout evaluates 50 player attributes against 18 tactical preferences — **inherited automatically from your club**, which owns its manager's playing style (see SCHEMA.md for the full dictionary). Pick your club, click a position on its formation, set your budget, run. If a manager plays a "High-Intensity Gegenpress," the system automatically prioritizes forwards with high stamina and defensive work rates, bypassing players who only look good on basic goal-scoring metrics.

### 2. The Total Cost of Ownership (TCO) Engine
Clubs do not pay for players all at once; they amortize the cost over the length of the contract. The Scout calculates the true annual burden on the club's balance sheet:
* **Transfer Fee Amortization + Annual Wages = Total Cost of Ownership**
* The engine automatically hides players who mathematically violate the club's defined Profit and Sustainability Rules (PSR), preventing unrealistic scouting.

### 3. Smart Archetype Recommendations
Instead of returning a massive, confusing list of hundreds of players, The Scout categorizes its top recommendations into three actionable business profiles:
* ⭐ **The Immediate Starter:** The highest overall tactical fit, regardless of premium cost.
* 📈 **The Moneyball Arbitrage:** A high tactical fit whose market valuation is heavily undervalued compared to their statistical output.
* 🌱 **The Developmental Upside:** A high-trajectory young player with lower wages but the latent attributes to grow into the system.

---

## 🏗️ Tech Stack

| Layer | Technology |
| :--- | :--- |
| Frontend | React 18 + TypeScript + Vite, Zustand (state), TanStack Query (data fetching) |
| Orchestration API | Java 21 + Spring Boot 3 (Web, WebFlux/WebClient, Data JPA, Redis cache) |
| Inference Engine | Python + FastAPI, PyTorch (Two-Tower model), pgvector client |
| Database | PostgreSQL 16 + pgvector (HNSW cosine index) |
| Cache | Redis 7 |
| Migrations | Flyway (schema versioned in `backend/src/main/resources/db/migration`) |

See [ARCHITECTURE.md](ARCHITECTURE.md) for the full system design and request lifecycle.

---

## 📁 Repository Structure

```
TheScout-main/
├── frontend/                    # React + Vite + TypeScript client
│   └── src/
│       ├── api/                 # API client functions
│       ├── components/          # Shared UI (common/, layout/)
│       ├── features/            # Feature modules
│       │   ├── club/            # Country → League → Club cascade
│       │   ├── tactics/         # Formation-aware SVG pitch picker
│       │   ├── budget/          # TCO / budget constraint UI
│       │   └── recommendations/ # Archetype result cards
│       ├── hooks/  pages/  store/  types/  utils/
│
├── backend/                     # Spring Boot orchestration service
│   └── src/main/java/com/thescout/
│       ├── controller/          # REST endpoints
│       ├── service/
│       │   ├── finance/         # TCO engine (BigDecimal, PSR rules)
│       │   └── scouting/        # Cache hashing, archetype hydration
│       ├── client/              # WebClient → ML service calls
│       ├── domain/  repository/  dto/  config/
│   └── src/main/resources/db/migration/   # Flyway SQL migrations
│
├── ml-service/                  # FastAPI ML inference service
│   └── app/
│       ├── api/                 # Routers / endpoints
│       ├── core/                # Settings (pydantic-settings)
│       ├── models/              # Two-Tower model + weights
│       ├── schemas/             # Pydantic request/response models
│       ├── services/            # Vector gen, similarity search, bucketing
│       └── db/                  # DB session / pgvector queries
│
└── docker-compose.yml           # Postgres (pgvector) + Redis
```

---

## 🚀 Getting Started

### Prerequisites
* Node.js 18+, Java 21 + Maven, Python 3.11+, Docker

### 1. Infrastructure (Postgres + Redis)
```bash
docker compose up -d
```

### 2. Backend — http://localhost:8080
```bash
cd backend
cp .env.example .env   # defaults work with docker compose
mvn spring-boot:run    # Flyway creates schema on first run
```

### 3. ML Service — http://localhost:8000
```bash
cd ml-service
cp .env.example .env
python -m venv .venv && .venv\Scripts\activate   # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### 4. Frontend — http://localhost:5173
```bash
cd frontend
cp .env.example .env
npm install
npm run dev            # /api requests proxied to backend on :8080
```

---

## 🎯 The Vision
The Scout proves that sports analytics is no longer just about tracking distance run. It is a multi-objective optimization problem that balances predictive on-pitch performance with strict financial risk management.
