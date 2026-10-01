"""HTTP endpoints. Thin layer: validate -> embed -> search -> bucket -> respond."""

from fastapi import APIRouter

from app.db.queries import find_nearest_players
from app.db.session import SessionLocal
from app.schemas.attributes import player_attrs_to_vector
from app.schemas.requests import PlayerEmbedRequest, ScoutRequest
from app.schemas.responses import ScoutResponse
from app.services.archetype_service import bucket_archetypes
from app.services.embedding_service import (
    embed_club_profile,
    embed_player_attributes,
    is_trained,
)

router = APIRouter()


@router.post("/scout", response_model=ScoutResponse)
def scout(request: ScoutRequest) -> ScoutResponse:
    """Main pipeline: club profile -> target vector -> pgvector search -> archetypes."""
    target = embed_club_profile(request.club)
    with SessionLocal() as session:
        rows = find_nearest_players(
            session,
            target,
            request.constraints,
            position_code=request.position_code,
            exclude_club_id=request.club.club_id,
        )
    buckets = bucket_archetypes(rows)
    return ScoutResponse(**buckets, backend="two_tower" if is_trained() else "baseline")


@router.post("/embed/player")
def embed_player(request: PlayerEmbedRequest) -> dict:
    """Debug/utility: embed one player's attributes (same code rebuild job uses)."""
    vector = player_attrs_to_vector(request.attributes)
    return {"player_id": request.player_id, "embedding": embed_player_attributes(vector)}
