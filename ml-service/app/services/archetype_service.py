"""Buckets the top-K nearest players into the three business archetypes.

Rules are deliberately simple and documented — tune the thresholds as real
data arrives, don't add abstraction until then.
"""

from app.schemas.responses import PlayerMatch

STARTER_COUNT = 10      # best raw fits
MONEYBALL_COUNT = 10    # good fits that are cheap
UPSIDE_AGE_CUTOFF = 23  # "young" for the developmental bucket
UPSIDE_COUNT = 10       # high-potential youngsters
MIN_UPSIDE_POTENTIAL = 0.7


def _to_match(row: dict) -> PlayerMatch:
    return PlayerMatch(player_id=row["id"], synergy_score=float(row["synergy_score"]))


def bucket_archetypes(rows: list[dict]) -> dict[str, list[PlayerMatch]]:
    """rows = find_nearest_players() output, already sorted by synergy desc."""
    starter = [_to_match(r) for r in rows[:STARTER_COUNT]]

    # Moneyball: high fit relative to cost. Cheap = below-median market value of this result set.
    valued = [r for r in rows if r.get("market_value")]
    median_value = sorted(r["market_value"] for r in valued)[len(valued) // 2] if valued else 0
    moneyball = [_to_match(r) for r in valued if r["market_value"] <= median_value][:MONEYBALL_COUNT]

    # Upside: young + high growth ceiling, ranked by potential then synergy.
    upside_rows = sorted(
        (r for r in rows
         if (r.get("age") or 99) <= UPSIDE_AGE_CUTOFF
         and (r.get("potential_ability") or 0) >= MIN_UPSIDE_POTENTIAL),
        key=lambda r: (r["potential_ability"], r["synergy_score"]),
        reverse=True,
    )
    upside = [_to_match(r) for r in upside_rows[:UPSIDE_COUNT]]

    return {"immediate_starter": starter, "moneyball_arbitrage": moneyball, "developmental_upside": upside}
