package com.thescout.service.finance;

import com.thescout.domain.Player;
import org.springframework.stereotype.Component;

import java.math.BigDecimal;
import java.math.RoundingMode;

/**
 * Total Cost of Ownership engine — BigDecimal only, never double/float.
 * TCO = (transfer fee / contract years) + annual wage  (per SCHEMA.md §3).
 */
@Component
public class TcoCalculator {

    /** Annual balance-sheet burden of signing this player. */
    public BigDecimal annualTco(Player player, BigDecimal transferFee) {
        int years = Math.max(player.getContractYearsRemaining() == null ? 1
                : player.getContractYearsRemaining(), 1);
        BigDecimal amortized = transferFee.divide(BigDecimal.valueOf(years), 2, RoundingMode.HALF_UP);
        BigDecimal wage = player.getSalaryExpectation() != null
                ? player.getSalaryExpectation()
                : player.getAnnualWage();
        return amortized.add(wage);
    }

    /** Whether the player's annualized fee plus wages exceed the club's limit. */
    public boolean violatesPsr(Player player, BigDecimal transferFee, BigDecimal budget) {
        return annualTco(player, transferFee).compareTo(budget) > 0;
    }
}
