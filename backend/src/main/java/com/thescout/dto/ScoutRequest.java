package com.thescout.dto;

import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;
import jakarta.validation.constraints.PositiveOrZero;

import java.math.BigDecimal;

/**
 * Client payload: which club is scouting, which pitch position, and the
 * financial guardrails. Tactics are NOT sent — they are inherited from the
 * club's stored profile (SCHEMA.md §2, ARCHITECTURE.md §3).
 */
public record ScoutRequest(
        @NotNull @Positive Long clubId,
        @NotBlank String positionCode,
        @NotNull @Valid Constraints constraints
) {
    public record Constraints(
            @NotNull @Positive BigDecimal transferBudgetLimit,
            @NotNull @Positive BigDecimal wageCapLimitAnnual,
            @Min(16) @Max(45) int maxAgePolicy,
            @PositiveOrZero int nonEuSlotsAvailable
    ) {}

    /** Deterministic cache key — identical requests hit Redis, not the ML service. */
    public String cacheKey() {
        Constraints constraints = this.constraints;
        return "req:club%d:pos%s:budg%s:wage%s:age%d:neu%d".formatted(
                clubId, positionCode,
                constraints.transferBudgetLimit().stripTrailingZeros().toPlainString(),
                constraints.wageCapLimitAnnual().stripTrailingZeros().toPlainString(),
                constraints.maxAgePolicy(), constraints.nonEuSlotsAvailable());
    }
}
