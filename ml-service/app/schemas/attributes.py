"""Canonical attribute ordering for The Scout.

These lists are the single source of truth for converting JSONB attributes
into fixed-position feature vectors. Order must never change once a model is
trained — append new attributes at the END of each list.

Full field definitions and data sources: see SCHEMA.md at repo root.
"""

# 46 core attributes from the spec + 4 added inputs = 50-dimensional input.
PLAYER_ATTRIBUTES = [
    # --- Physical ---
    "acceleration",
    "sprint_speed",
    "agility",
    "balance",
    "jumping_reach",
    "strength",
    "stamina",
    "natural_fitness",
    "injury_proneness",
    "preferred_foot_left",
    "preferred_foot_right",
    # --- Mental ---
    "aggression",
    "anticipation",
    "bravery",
    "composure",
    "concentration",
    "decisions",
    "determination",
    "flair",
    "leadership",
    "off_the_ball",
    "positioning",
    "teamwork",
    "vision",
    "work_rate",
    # --- Technical ---
    "passing_short",
    "technique_first_touch",
    "dribbling_close_control",
    "finishing_box",
    "heading_accuracy",
    "long_shots",
    "crossing_delivery",
    "tackling_clean",
    "marking_tightness",
    "set_pieces",
    # --- Event data (per-90 positional percentiles) ---
    "xg_p90",
    "xa_p90",
    "progressive_carries_p90",
    "progressive_passes_p90",
    "sca_p90",
    "pass_completion_under_pressure",
    "defensive_duel_win_pct",
    "aerial_duel_win_pct",
    "padj_interceptions",
    "padj_tackles",
    "pressures_final_third",
    # --- Added inputs (see SCHEMA.md §1.2 Extended) ---
    "weak_foot",
    "consistency",
    "fouls_committed_p90",
    "key_passes_p90",
]

# 18 club tactical inputs (17 original + set_piece_reliance).
# Owned by the club entity — tactics are a property of the club, not user input.
CLUB_TACTIC_ATTRIBUTES = [
    # --- In Possession ---
    "build_up_tempo",
    "passing_directness",
    "attacking_width",
    "positional_freedom",
    "cross_frequency",
    "box_overload",
    # --- Out of Possession ---
    "defensive_line_height",
    "line_of_engagement",
    "pressing_intensity_ppda",
    "pressing_trap_wide",
    "pressing_trap_inside",
    "marking_system_zonal",
    "tackling_aggression",
    # --- Transitions ---
    "attacking_transition_counter",
    "defensive_transition_counterpress",
    "gk_distribution_short",
    "gk_distribution_long",
    # --- Added ---
    "set_piece_reliance",
]


def player_attrs_to_vector(attributes: dict) -> list[float]:
    """JSONB attribute dict → fixed-order float vector. Missing keys default to 0.5
    (neutral) so incomplete data degrades gracefully instead of skewing results."""
    return [float(attributes.get(name, 0.5)) for name in PLAYER_ATTRIBUTES]


def club_tactics_to_vector(tactics: dict) -> list[float]:
    """Club tactics dict → fixed-order float vector."""
    return [float(tactics.get(name, 0.5)) for name in CLUB_TACTIC_ATTRIBUTES]
