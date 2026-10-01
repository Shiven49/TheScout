"""Deterministic baseline embedding — used until trained Two-Tower weights exist.

Idea: a hand-crafted map converts club tactics into a "desired player attribute
profile" (what attributes does a high-pressing, wide, counter-attacking system
reward?). A fixed seeded projection matrix then embeds both that profile and
each player's attribute vector into the same 50-dim space.

Because the same matrix projects both sides, cosine similarity ≈ weighted dot
product of (tactics -> desired attributes) vs (actual attributes). It's crude
but produces sane rankings with zero training data.
"""

import numpy as np

from app.core.config import settings
from app.schemas.attributes import PLAYER_ATTRIBUTES

_DIM = settings.embedding_dim
_ATTR_INDEX = {name: i for i, name in enumerate(PLAYER_ATTRIBUTES)}

# Club tactic -> {player_attribute: weight}. Positive = rewarded, negative = penalized.
TACTIC_WEIGHTS: dict[str, dict[str, float]] = {
    "build_up_tempo": {"decisions": 0.8, "passing_short": 0.7, "technique_first_touch": 0.5},
    "passing_directness": {"progressive_passes_p90": 0.8, "long_shots": 0.3, "vision": 0.6},
    "attacking_width": {"crossing_delivery": 0.8, "off_the_ball": 0.4},  # width pulls wide skills
    "positional_freedom": {"flair": 0.6, "off_the_ball": 0.6},
    "cross_frequency": {"crossing_delivery": 0.9, "heading_accuracy": 0.4},
    "box_overload": {"off_the_ball": 0.7, "finishing_box": 0.5},
    "defensive_line_height": {"sprint_speed": 0.7, "anticipation": 0.6},
    "line_of_engagement": {"pressures_final_third": 0.9, "work_rate": 0.6},
    "pressing_intensity_ppda": {"stamina": 0.8, "work_rate": 0.9, "fouls_committed_p90": -0.4},
    "pressing_trap_wide": {"padj_interceptions": 0.5},
    "pressing_trap_inside": {"padj_tackles": 0.5, "defensive_duel_win_pct": 0.4},
    "marking_system_zonal": {"positioning": 0.7, "teamwork": 0.5},
    "tackling_aggression": {"tackling_clean": 0.7, "aggression": 0.5, "fouls_committed_p90": -0.6},
    "attacking_transition_counter": {"acceleration": 0.8, "sprint_speed": 0.7, "progressive_carries_p90": 0.6},
    "defensive_transition_counterpress": {"work_rate": 0.8, "anticipation": 0.6},
    "gk_distribution_short": {"composure": 0.4, "passing_short": 0.5},
    "gk_distribution_long": {"jumping_reach": 0.5, "aerial_duel_win_pct": 0.6},
    "set_piece_reliance": {"set_pieces": 0.9, "heading_accuracy": 0.5},
}

# Fixed projection: seeded so results are reproducible across restarts.
_PROJECTION = np.random.RandomState(42).randn(len(PLAYER_ATTRIBUTES), _DIM).astype(np.float32)
_PROJECTION /= np.linalg.norm(_PROJECTION, axis=0, keepdims=True)  # unit columns


def _desired_profile(tactics: dict) -> np.ndarray:
    """Coach tactics -> desired player attribute profile (len = PLAYER_ATTRIBUTES)."""
    profile = np.zeros(len(PLAYER_ATTRIBUTES), dtype=np.float32)
    for tactic, value in tactics.items():
        weights = TACTIC_WEIGHTS.get(tactic)
        if not weights:
            continue
        for attr, w in weights.items():
            idx = _ATTR_INDEX.get(attr)
            if idx is not None:
                profile[idx] += float(value) * w
    return profile


def club_baseline_embedding(tactics: dict) -> list[float]:
    return (_desired_profile(tactics) @ _PROJECTION).tolist()


def player_baseline_embedding(attribute_vector: list[float]) -> list[float]:
    return (np.asarray(attribute_vector, dtype=np.float32) @ _PROJECTION).tolist()
