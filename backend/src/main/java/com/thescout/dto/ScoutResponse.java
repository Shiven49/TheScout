package com.thescout.dto;

import java.util.List;

/**
 * Final hydrated payload returned to the React client. Player objects carry
 * full relational metadata (name, club, crest) fetched in one batch query.
 */
public record ScoutResponse(
        List<PlayerCard> immediateStarter,
        List<PlayerCard> moneyballArbitrage,
        List<PlayerCard> developmentalUpside
) {
    public record PlayerCard(
            Long playerId,
            String name,
            String club,
            String league,
            String country,
            String position,
            Integer age,
            Double synergyScore
    ) {}
}
