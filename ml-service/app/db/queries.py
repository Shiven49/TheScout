"""pgvector similarity search with constraint pre-filters.

Filters run as SQL WHERE clauses (age, wages, non-EU, budget, position,
same-club exclusion) before the <=> cosine-distance ranking, so we never
embed-search players the club couldn't sign anyway. Search is global across
leagues — Country/League in the UI only identify the user's club.
Spring Boot still owns the authoritative TCO math; the budget filter here is
a cheap first pass.
"""

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.schemas.requests import ClubConstraints

# Strict position_code match can empty results — adjacent roles are acceptable.
POSITION_COMPAT: dict[str, list[str]] = {
    "GK": ["GK"],
    "RB": ["RB", "RWB"], "RWB": ["RWB", "RB"],
    "LB": ["LB", "LWB"], "LWB": ["LWB", "LB"],
    "CB": ["CB"],
    "DM": ["DM", "CM"],
    "CM": ["CM", "DM", "AM"],
    "AM": ["AM", "CM", "CF"],
    "RM": ["RM", "RW"], "LM": ["LM", "LW"],
    "RW": ["RW", "RM", "AM"], "LW": ["LW", "LM", "AM"],
    "CF": ["CF", "ST", "AM"], "ST": ["ST", "CF"],
}

_SEARCH_SQL = text("""
    SELECT id, market_value, age, potential_ability,
           1 - (embedding <=> :target::vector) AS synergy_score
    FROM players
    WHERE embedding IS NOT NULL
      AND position_code = ANY(:positions)
      AND (club_id IS NULL OR club_id != :exclude_club)
      AND age <= :max_age
      AND (salary_expectation IS NULL OR salary_expectation <= :wage_cap)
      AND (market_value IS NULL OR market_value <= :budget)
      AND (:allow_non_eu OR nationality_non_eu = false)
    ORDER BY embedding <=> :target::vector
    LIMIT :k
""")


def find_nearest_players(
    session: Session,
    target_vector: list[float],
    constraints: ClubConstraints,
    position_code: str,
    exclude_club_id: int | None,
) -> list[dict]:
    """Top-K nearest neighbors to the club's ideal vector, pre-filtered."""
    positions = POSITION_COMPAT.get(position_code, [position_code])
    rows = session.execute(
        _SEARCH_SQL.bindparams(),
        {
            "target": "[" + ",".join(str(x) for x in target_vector) + "]",
            "positions": positions,
            "exclude_club": exclude_club_id if exclude_club_id is not None else -1,
            "max_age": constraints.max_age_policy,
            "wage_cap": constraints.wage_cap_limit_annual,
            "budget": constraints.transfer_budget_limit,
            "allow_non_eu": constraints.non_eu_slots_available > 0,
            "k": settings.top_k,
        },
    ).mappings()
    return [dict(r) for r in rows]
