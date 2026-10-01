package com.thescout.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;

import java.math.BigDecimal;

/**
 * Client payload: which club is scouting, which pitch position, and the
 * financial guardrails. Tactics are NOT sent — they are inherited from the
 * club's stored profile (SCHEMA.md §2, ARCHITECTURE.md §3).
 */
public record ScoutRequest(
        @NotNull Long clubId,
        @NotBlank String positionCode,
        @NotNull @Positive BigDecimal transferBudgetLimit,
        @NotNull @Positive BigDecimal wageCapLimitAnnual,
        int maxAgePolicy,
        int nonEuSlotsAvailable
) {
    /** Deterministic cache key — identical requests hit Redis, not the ML service. */
    public String cacheKey() {
        return "req:club%d:pos%s:budg%s:wage%s:age%d:neu%d".formatted(
                clubId, positionCode,
                transferBudgetLimit.stripTrailingZeros().toPlainString(),
                wageCapLimitAnnual.stripTrailingZeros().toPlainString(),
                maxAgePolicy, nonEuSlotsAvailable);
    }
}
