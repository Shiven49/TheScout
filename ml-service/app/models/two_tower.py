"""Two-Tower embedding model.

Club tower:   club profile -> 50-dim "ideal player" vector
              inputs: 18 tactics + learned embeddings for club_id, country,
              league + division scalar — the model can learn "club X fits
              player type Y" beyond raw tactics.
Player tower: 50 attributes -> 50-dim embedding

Both outputs are L2-normalized so dot product == cosine similarity, which is
exactly what pgvector's <=> operator ranks by.

Training data arrives later (see SCHEMA.md §5). Until weights exist,
embedding_service falls back to the deterministic baseline projection.
"""

import os
import zlib

import torch
import torch.nn as nn
import torch.nn.functional as F

from app.core.config import settings
from app.schemas.attributes import CLUB_TACTIC_ATTRIBUTES, PLAYER_ATTRIBUTES

CLUB_EMB_DIM = 16
GEO_EMB_DIM = 8


def _bucket(value, buckets: int) -> int:
    """Deterministic hash -> embedding row. crc32 keeps strings stable across runs."""
    if isinstance(value, int):
        return value % buckets
    return zlib.crc32(str(value).encode()) % buckets


def club_index(club_id: int) -> int:
    return _bucket(club_id, settings.club_embed_buckets)


def geo_index(name: str) -> int:
    return _bucket(name, settings.geo_embed_buckets)


class ClubTower(nn.Module):
    """Encodes a club's style + identity into a target vector."""

    def __init__(self, embedding_dim: int) -> None:
        super().__init__()
        self.club_embed = nn.Embedding(settings.club_embed_buckets, CLUB_EMB_DIM)
        self.geo_embed = nn.Embedding(settings.geo_embed_buckets, GEO_EMB_DIM)
        in_dim = len(CLUB_TACTIC_ATTRIBUTES) + CLUB_EMB_DIM + 2 * GEO_EMB_DIM + 1  # +1 = division
        self.net = nn.Sequential(
            nn.Linear(in_dim, 128),
            nn.ReLU(),
            nn.Linear(128, embedding_dim),
        )

    def forward(
        self,
        tactics: torch.Tensor,      # (B, 18)
        club_ids: torch.Tensor,     # (B,) bucket indices
        countries: torch.Tensor,    # (B,) bucket indices
        leagues: torch.Tensor,      # (B,) bucket indices
        divisions: torch.Tensor,    # (B, 1) normalized
    ) -> torch.Tensor:
        x = torch.cat(
            [tactics, self.club_embed(club_ids), self.geo_embed(countries),
             self.geo_embed(leagues), divisions],
            dim=-1,
        )
        return F.normalize(self.net(x), dim=-1)


class PlayerTower(nn.Module):
    """Encodes the 50 player attributes into an embedding."""

    def __init__(self, embedding_dim: int) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(len(PLAYER_ATTRIBUTES), 128),
            nn.ReLU(),
            nn.Linear(128, embedding_dim),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return F.normalize(self.net(x), dim=-1)


class TwoTowerModel(nn.Module):
    def __init__(self, embedding_dim: int | None = None) -> None:
        super().__init__()
        dim = embedding_dim or settings.embedding_dim
        self.club_tower = ClubTower(dim)
        self.player_tower = PlayerTower(dim)

    def encode_player(self, attributes: torch.Tensor) -> torch.Tensor:
        return self.player_tower(attributes)

    def encode_club(
        self,
        tactics: torch.Tensor,
        club_ids: torch.Tensor,
        countries: torch.Tensor,
        leagues: torch.Tensor,
        divisions: torch.Tensor,
    ) -> torch.Tensor:
        return self.club_tower(tactics, club_ids, countries, leagues, divisions)


def load_or_none() -> TwoTowerModel | None:
    """Load trained weights if present; None means 'use the baseline instead'."""
    path = settings.model_weights_path
    if not os.path.exists(path):
        return None
    model = TwoTowerModel()
    model.load_state_dict(torch.load(path, map_location="cpu"))
    model.eval()
    return model
