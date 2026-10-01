"""Request models — what Spring Boot sends us. Field names mirror SCHEMA.md.

The club's tactical profile arrives fully resolved (Java owns the clubs table);
this service stays stateless — no DB read for club data.
"""

from pydantic import BaseModel, Field


class ClubTactics(BaseModel):
    """All normalized 0.0-1.0 unless boolean. See SCHEMA.md §2."""

    # In possession
    build_up_tempo: float = Field(0.5, ge=0, le=1)
    passing_directness: float = Field(0.5, ge=0, le=1)
    attacking_width: float = Field(0.5, ge=0, le=1)
    positional_freedom: bool = False
    cross_frequency: float = Field(0.5, ge=0, le=1)
    box_overload: float = Field(0.5, ge=0, le=1)
    # Out of possession
    defensive_line_height: float = Field(0.5, ge=0, le=1)
    line_of_engagement: float = Field(0.5, ge=0, le=1)
    pressing_intensity_ppda: float = Field(0.5, ge=0, le=1)
    pressing_trap_wide: bool = False
    pressing_trap_inside: bool = False
    marking_system_zonal: bool = True
    tackling_aggression: float = Field(0.5, ge=0, le=1)
    # Transitions
    attacking_transition_counter: bool = False
    defensive_transition_counterpress: bool = False
    gk_distribution_short: bool = False
    gk_distribution_long: bool = False
    # Added
    set_piece_reliance: float = Field(0.0, ge=0, le=1)


class ClubProfile(BaseModel):
    """Tower-2 input: club identity + tactical style. Resolved by Java."""

    club_id: int
    country: str
    league: str
    division: int = 1
    tactics: ClubTactics


class ClubConstraints(BaseModel):
    """Hard filters applied before similarity search. EUR amounts in absolute value."""

    transfer_budget_limit: float = Field(..., gt=0)
    wage_cap_limit_annual: float = Field(..., gt=0)
    max_age_policy: int = Field(30, ge=16, le=45)
    non_eu_slots_available: int = Field(0, ge=0)


class ScoutRequest(BaseModel):
    club: ClubProfile
    position_code: str = Field(..., min_length=2, max_length=4)
    constraints: ClubConstraints


class PlayerEmbedRequest(BaseModel):
    """Payload for embedding/indexing a single player (used by rebuild_embeddings)."""

    player_id: int
    attributes: dict[str, float]
