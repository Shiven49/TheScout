# FUTURE.md — The Scout Roadmap

Living document tracking what's done, what remains, and how to run/train each piece. **Update this file whenever work lands.**

> **Project rule:** no placeholders, demo code, or fake data in finished areas. Stub files exist only where that layer isn't built yet (backend wiring, frontend UI) — each stub gets **replaced with real code when its layer is implemented**, not before.

---

## ✅ Done

| Area | Status |
| :--- | :--- |
| Monorepo structure | `frontend/`, `backend/`, `ml-service/` scaffolded |
| Infra | `docker-compose.yml` — Postgres+pgvector, Redis |
| Schema | Flyway V1 (table + HNSW index) + V2 (attributes JSONB, constraint columns) |
| Data spec | `SCHEMA.md` — attribute dictionary + ingestion + label format |
| ML service | **COMPLETE** — Two-Tower model, baseline fallback, `/scout` `/embed/*` routes, archetype bucketing, training + reindex scripts |
| Backend | Club entity, `/api/clubs` cascade endpoint, real ScoutService (club → tactics → cache → ML → hydrate), TCO calculator |
| Frontend | **COMPLETE** — single screen: cascade selects, formation pitch picker, budget panel, 3-archetype grid |

---

## ▶️ How to run (current state)

```bash
# 1. Database + cache
docker compose up -d

# 2. ML service — works immediately via baseline (no training needed)
cd ml-service
cp .env.example .env
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload        # http://localhost:8000/docs

# 3. Backend — schema auto-migrates via Flyway on boot
cd backend
cp .env.example .env
mvn spring-boot:run                  # http://localhost:8080

# 4. Frontend (skeleton renders placeholders)
cd frontend
cp .env.example .env
npm install && npm run dev           # http://localhost:5173
```

## 🏋️ How to train (when data team delivers)

1. **Load players** — bulk-insert JSON per SCHEMA.md §4 into `players` (SQL or an ingestion script)
2. **Baseline embeddings** — `python -m app.models.rebuild_embeddings` fills `embedding` for all rows (baseline projection, no weights needed)
3. **Deliver labels** — CSV per SCHEMA.md §5: `coach_tactics` (JSON), `player_id`, `fit_label` (0/1)
4. **Train** — `python -m app.models.train --data labels.csv --epochs 20` → saves `app/models/weights/two_tower.pt`
5. **Re-embed** — run `rebuild_embeddings` again so player vectors come from the trained tower
6. Restart `uvicorn` — `load_or_none()` picks up weights; responses switch `backend` field to `"two_tower"`

---

## 🔜 Remaining work (priority order)

### Frontend — done
- [x] ClubSelector cascade (Country → League → Club)
- [x] PitchPicker: SVG pitch rendered from club formation, click slot → position_code
- [x] BudgetPanel: budget slider + wage cap / max age / non-EU inputs
- [x] RecommendationGrid: 3 archetype sections, PlayerCard shows league/country
- [x] ScoutPage composition + loading/error/422 states; plain CSS (`styles.css`)
- [ ] Polish: crest/photo display once player data includes image URLs

### Backend
- [x] `ScoutService.run()`: club resolve → `@Cacheable` → `MlServiceClient` → `findAllByIdIn` hydration → `ScoutResponse`
- [x] Cache key hashing (`ScoutRequest.cacheKey()`)
- [x] `GET /api/clubs` cascade endpoint (division=1)
- [ ] `422` rejection path for PSR violations (`TcoCalculator.violatesPsr` exists, not yet wired into the request path)
- [ ] Error handling for ML service timeout/unavailable

### ML service — done pending real data
- [ ] Swap `BCEWithLogitsLoss` for contrastive/InfoNCE if labels support it
- [ ] Model versioning (weights path per version) if multiple models coexist

### Infra / ops
- [ ] Dockerfiles for each service + compose entries (currently only DB/Redis)
- [ ] `.env` management strategy for secrets (never commit real values)
- [ ] CI pipeline (lint + typecheck + tests)

### Data
- [ ] Data team delivery per SCHEMA.md (players + **clubs incl. tactical profiles + formations** + labels) — **no fake/seed data; dev waits on real data**
- [ ] Decide GK support — needs separate attribute block (not currently modeled)

---

## Decisions log

| Date | Decision | Why |
| :--- | :--- | :--- |
| — | JSONB for attributes over typed columns | Schema will evolve as data arrives; avoids migration churn |
| — | Baseline projection + Two-Tower | End-to-end works today; real model slots in via `load_or_none()` |
| — | Flyway owns all DDL | No container init scripts; schema versioned with code |
| — | No `__init__.py` except `api/` | Namespace packages keep imports working with less clutter |
| — | Sync WebClient, no queue | Redis cache absorbs the expensive path; MVP keeps infra thin |
| — | No placeholders/fake data in finished code | Stubs only exist for unbuilt layers and are replaced, never shipped |
| — | Tower 2 = Club tower (tactics + club/country/league/division embeddings) | Club style = manager style; identity embeddings let the model learn per-club fit patterns; exclusion is just `club_id !=` |
| — | Search is global, cascade only identifies the club | Results span all leagues; own-club players excluded via club_id |
| — | `position_code` + compat map instead of free text | Formation slots need normalized positions; compat map prevents empty result sets |
