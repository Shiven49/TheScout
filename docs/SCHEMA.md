# Data Schema Specification — The Scout

This document is the **contract between engineering and the data team**. It defines exactly what data the system consumes, in what format, and where each field typically comes from.

---

## 1. Entity: Player

Every player is one row in the `players` table. Relational fields live in columns; all rated attributes live in the `attributes` JSONB column.

### 1.1 Relational columns

| Column | Type | Required | Source suggestion | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `name` | string | yes | Any registry | Display name |
| `club` | string | yes | Any registry | Current club |
| `position` | string | yes | Any registry | e.g. `ST`, `CM`, `CB`, `GK` |
| `age` | integer | yes | Registry | Years |
| `market_value` | numeric | yes | Transfermarkt | EUR |
| `annual_wage` | numeric | yes | Capology / club filings | EUR, gross annual |
| `nationality_non_eu` | boolean | yes | Registry | `true` if player needs a non-EU registration slot |
| `contract_years_remaining` | integer | yes | Transfermarkt / club filings | Years left on current contract — **required for TCO amortization** |
| `salary_expectation` | numeric | recommended | Agent reports / Capology | Expected annual wage at buying club — tested against `wage_cap_limit` |
| `potential_ability` | float 0–1 | yes for <23s | Scouting dept / FM-style PA | Growth ceiling — **required for Developmental Upside archetype** |
| `minutes_played_last_season` | integer | yes | StatsBomb / Opta / FBref | Sample-size weight for all `_p90` stats |
| `club_id` | FK → clubs.id | yes | — | Enables same-club exclusion |
| `country` | string | yes | — | Country of the player's *league* (not nationality) |
| `league` | string | yes | — | League the player plays in (display + filters) |
| `division` | integer | yes | — | 1 = top flight |
| `position_code` | string(4) | yes | — | Normalized slot: `GK RB RWB CB LB LWB DM CM AM RM LM RW LW CF ST` |
| `attributes` | JSONB | yes | — | All fields in §1.2 |
| `embedding` | vector(50) | generated | — | Written by `rebuild_embeddings.py`, never sourced |

### 1.2 `attributes` JSONB — normalized values

All values normalized to **0.0–1.0** unless noted. For event-data stats, use **positional percentiles** (a fullback's 0.3 xG/90 is excellent; a striker's is not) with a **minimum 900 minutes** played filter — flag players below threshold with a low `minutes_played_last_season` instead of guessing.

#### Physical (11)
| attribute | type | source suggestion |
| :--- | :--- | :--- |
| `acceleration` | continuous | GPS/tracking or ratings DB |
| `sprint_speed` | continuous | GPS/tracking or ratings DB |
| `agility` | continuous | ratings DB |
| `balance` | continuous | ratings DB |
| `jumping_reach` | continuous | ratings DB |
| `strength` | continuous | ratings DB |
| `stamina` | continuous | ratings DB |
| `natural_fitness` | continuous | ratings DB |
| `injury_proneness` | continuous | injury history — **lower is better** |
| `preferred_foot_left` | boolean | registry |
| `preferred_foot_right` | boolean | registry |

#### Mental (14)
| attribute | source suggestion |
| :--- | :--- |
| `aggression`, `anticipation`, `bravery`, `composure`, `concentration`, `decisions`, `determination`, `flair`, `leadership`, `off_the_ball`, `positioning`, `teamwork`, `vision`, `work_rate` | ratings DB (FM-style) or scouting grades |

#### Technical (10)
| attribute | source suggestion |
| :--- | :--- |
| `passing_short`, `technique_first_touch`, `dribbling_close_control`, `finishing_box`, `heading_accuracy`, `long_shots`, `crossing_delivery`, `tackling_clean`, `marking_tightness`, `set_pieces` | ratings DB or scouting grades |

#### Event Data (11) — per-90, positional percentile
| attribute | source suggestion |
| :--- | :--- |
| `xg_p90` | StatsBomb / Opta / FBref |
| `xa_p90` | StatsBomb / Opta / FBref |
| `progressive_carries_p90` | StatsBomb / Opta / FBref |
| `progressive_passes_p90` | StatsBomb / Opta / FBref |
| `sca_p90` | FBref (Shot-Creating Actions) |
| `pass_completion_under_pressure` | StatsBomb pressure data |
| `defensive_duel_win_pct` | Opta duels |
| `aerial_duel_win_pct` | Opta duels |
| `padj_interceptions` | StatsBomb (possession-adjusted) |
| `padj_tackles` | StatsBomb (possession-adjusted) |
| `pressures_final_third` | StatsBomb / FBref pressures |

#### Extended (5) — added attributes, feed the embedding directly
| attribute | why it exists |
| :--- | :--- |
| `weak_foot` | `preferred_foot_*` flags say *which* foot, not how good the weak one is |
| `consistency` | separates "occasionally brilliant" from reliable starters; used in archetype bucketing |
| `fouls_committed_p90` | discipline counterweight for aggressive pressing systems |
| `key_passes_p90` | chance creation alongside xA/SCA |
| `consistency` + `minutes_played_last_season` (column) | let downstream logic weight small-sample stats correctly |

---

## 2. Entity: Club (Tower 2 input — stored, not request-time)

Tactics are **owned by the club**, never entered by the user. The user's club
determines the entire tactical profile; when a club changes manager or style,
the data team updates its `tactics` row in place.

`clubs` table columns:

| column | type | notes |
| :--- | :--- | :--- |
| `name` | string | unique |
| `manager_name` | string | informational; profiles are club-level |
| `country` | string | for the UI cascade + club-tower geo embedding |
| `league` | string | for cascade + club-tower geo embedding |
| `division` | integer | 1 = top flight (current scope) |
| `formation` | string | e.g. `4-3-3` — drives the pitch picker UI |
| `tactics` | JSONB | the 18 inputs below |

**⚠️ Data sourcing flag:** club tactical profiles and formations are not
scrapable stats — they need analyst judgment or Wyscout/FM-style team data.
This is required before the system produces meaningful results.

18 tactical inputs stored per club:

| group | attribute | encoding |
| :--- | :--- | :--- |
| In Possession | `build_up_tempo` | 0=slow → 1=frenetic |
| | `passing_directness` | 0=tiki-taka → 1=route one |
| | `attacking_width` | 0=narrow → 1=wide |
| | `positional_freedom` | bool |
| | `cross_frequency` | 0–1 |
| | `box_overload` | 0–1 |
| Out of Possession | `defensive_line_height` | 0=deep → 1=high line |
| | `line_of_engagement` | 0=own box → 1=opposition box |
| | `pressing_intensity_ppda` | 0–1 (PPDA inverted) |
| | `pressing_trap_wide` | bool |
| | `pressing_trap_inside` | bool |
| | `marking_system_zonal` | bool (false=man-to-man) |
| | `tackling_aggression` | 0–1 |
| Transitions | `attacking_transition_counter` | bool |
| | `defensive_transition_counterpress` | bool |
| | `gk_distribution_short` | bool |
| | `gk_distribution_long` | bool |
| *(added)* | `set_piece_reliance` | 0–1 — major tactical lever previously unmodeled |

## 3. Entity: Club Constraints (request-time input)

| field | type | enforced by |
| :--- | :--- | :--- |
| `transfer_budget_limit` | integer EUR | Spring Boot TCO engine (amortization) |
| `wage_cap_limit_annual` | integer EUR | filter vs `salary_expectation` |
| `max_age_policy` | integer | hard filter on `age` |
| `non_eu_slots_available` | integer | if 0, exclude `nationality_non_eu` players |

---

## 4. Ingestion format

One JSON object per player. POST to `ml-service` indexing endpoint or bulk-load via SQL:

```json
{
  "name": "Example Player",
  "club": "Example FC",
  "position": "CM",
  "age": 23,
  "market_value": 18000000,
  "annual_wage": 2400000,
  "nationality_non_eu": false,
  "contract_years_remaining": 3,
  "salary_expectation": 3000000,
  "potential_ability": 0.82,
  "minutes_played_last_season": 2650,
  "attributes": {
    "acceleration": 0.71,
    "...": "all 50 attributes, 0.0-1.0"
  }
}
```

## 5. Training labels (for `train.py`)

The Two-Tower model learns from fit judgments. Labels are intentionally tiny —
both towers resolve their inputs from the database. Deliver a CSV/parquet:

| column | meaning |
| :--- | :--- |
| `club_id` | FK to `clubs.id` — tactics + identity resolve from the club row |
| `player_id` | FK to `players.id` |
| `fit_label` | `1` = good tactical fit, `0` = poor fit (graded by analysts or derived from successful signings) |

Until labels arrive, the service runs a deterministic **baseline projection** (`app/services/baseline.py`) so the pipeline works end-to-end.
