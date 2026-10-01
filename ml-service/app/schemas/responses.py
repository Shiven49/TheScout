"""Response models — what Spring Boot receives back.

Deliberately lightweight: only IDs and scores cross the wire. Java hydrates
names/photos/club data from Postgres itself (see ARCHITECTURE.md §3 step 7).
"""

from pydantic import BaseModel


class PlayerMatch(BaseModel):
    player_id: int
    synergy_score: float  # cosine similarity 0-1, higher = better tactical fit


class ScoutResponse(BaseModel):
    immediate_starter: list[PlayerMatch] = []
    moneyball_arbitrage: list[PlayerMatch] = []
    developmental_upside: list[PlayerMatch] = []
    backend: str = "baseline"  # "two_tower" once trained weights exist — aids debugging
