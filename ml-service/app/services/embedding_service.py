"""Embedding entry point: Two-Tower when trained weights exist, baseline otherwise.

Callers never need to know which backend produced the vector — `is_trained()`
is exposed only so responses can label the backend for debugging.
"""

import torch

from app.models.two_tower import (
    TwoTowerModel,
    club_index,
    geo_index,
    load_or_none,
)
from app.schemas.attributes import club_tactics_to_vector
from app.schemas.requests import ClubProfile
from app.services.baseline import club_baseline_embedding, player_baseline_embedding

_MODEL: TwoTowerModel | None = load_or_none()


def is_trained() -> bool:
    return _MODEL is not None


def embed_club_profile(club: ClubProfile) -> list[float]:
    """Club profile -> 50-dim ideal-player target vector."""
    tactics = club.tactics.model_dump()
    if _MODEL is None:
        # Baseline uses tactics only — club identity contributes nothing untrained.
        return club_baseline_embedding(tactics)
    with torch.no_grad():
        vec = torch.tensor([club_tactics_to_vector(tactics)], dtype=torch.float32)
        club_id = torch.tensor([club_index(club.club_id)])
        country = torch.tensor([geo_index(club.country)])
        league = torch.tensor([geo_index(club.league)])
        division = torch.tensor([[float(club.division)]])
        return _MODEL.encode_club(vec, club_id, country, league, division)[0].tolist()


def embed_player_attributes(attribute_vector: list[float]) -> list[float]:
    if _MODEL is None:
        return player_baseline_embedding(attribute_vector)
    with torch.no_grad():
        vec = torch.tensor([attribute_vector], dtype=torch.float32)
        return _MODEL.encode_player(vec)[0].tolist()
