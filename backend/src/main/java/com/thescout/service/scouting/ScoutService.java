package com.thescout.service.scouting;

import com.thescout.client.MlServiceClient;
import com.thescout.domain.Club;
import com.thescout.domain.Player;
import com.thescout.dto.ScoutRequest;
import com.thescout.dto.ScoutResponse;
import com.thescout.dto.ScoutResponse.PlayerCard;
import com.thescout.repository.ClubRepository;
import com.thescout.repository.PlayerRepository;
import com.thescout.service.finance.TcoCalculator;
import org.springframework.cache.annotation.Cacheable;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

import java.math.BigDecimal;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * Orchestrates ARCHITECTURE.md §3:
 *   resolve club -> (cache hit returns early) -> ML service -> batch hydration.
 *
 * Tactics come from the club row, never the client. The ML service returns
 * player IDs + synergy scores; Java hydrates display fields in one IN-query.
 */
@Service
public class ScoutService {

    private static final List<String> BUCKETS =
            List.of("immediate_starter", "moneyball_arbitrage", "developmental_upside");

    private final ClubRepository clubRepository;
    private final PlayerRepository playerRepository;
    private final MlServiceClient mlClient;
    private final TcoCalculator tcoCalculator;

    public ScoutService(ClubRepository clubRepository,
                        PlayerRepository playerRepository,
                        MlServiceClient mlClient,
                        TcoCalculator tcoCalculator) {
        this.clubRepository = clubRepository;
        this.playerRepository = playerRepository;
        this.mlClient = mlClient;
        this.tcoCalculator = tcoCalculator;
    }

    @Cacheable(cacheNames = "scout", key = "#request.cacheKey()")
    public ScoutResponse run(ScoutRequest request) {
        Club club = clubRepository.findById(request.clubId())
                .orElseThrow(() -> new ResponseStatusException(
                        HttpStatus.NOT_FOUND, "Club not found: " + request.clubId()));
        ScoutRequest.Constraints constraints = request.constraints();

        Map<String, Object> payload = Map.of(
                "club", Map.of(
                        "club_id", club.getId(),
                        "country", club.getCountry(),
                        "league", club.getLeague(),
                        "division", club.getDivision(),
                        "tactics", club.getTactics()),
                "position_code", request.positionCode(),
                "constraints", Map.of(
                        "transfer_budget_limit", constraints.transferBudgetLimit(),
                        "wage_cap_limit_annual", constraints.wageCapLimitAnnual(),
                        "max_age_policy", constraints.maxAgePolicy(),
                        "non_eu_slots_available", constraints.nonEuSlotsAvailable()));

        Map<String, Object> mlResponse = mlClient.scout(payload);
        return hydrate(mlResponse, constraints.transferBudgetLimit());
    }

    /** ML returns {bucket: [{player_id, synergy_score}]} — hydrate in one query, preserving order. */
    @SuppressWarnings("unchecked")
    private ScoutResponse hydrate(Map<String, Object> mlResponse, BigDecimal budgetLimit) {
        Map<String, List<Map<String, Object>>> buckets = BUCKETS.stream()
                .collect(Collectors.toMap(Function.identity(),
                        b -> (List<Map<String, Object>>) mlResponse.getOrDefault(b, List.of())));

        List<Long> ids = buckets.values().stream().flatMap(List::stream)
                .map(m -> ((Number) m.get("player_id")).longValue()).distinct().toList();
        Map<Long, Player> byId = playerRepository.findAllByIdIn(ids).stream()
                .collect(Collectors.toMap(Player::getId, Function.identity()));

        List<List<PlayerCard>> hydrated = BUCKETS.stream()
                .map(b -> buckets.get(b).stream()
                        .filter(m -> {
                            Player player = byId.get(((Number) m.get("player_id")).longValue());
                            return player != null && hasKnownCosts(player)
                                    && !tcoCalculator.violatesPsr(
                                            player, player.getMarketValue(), budgetLimit);
                        })
                        .map(m -> {
                            Player player = byId.get(((Number) m.get("player_id")).longValue());
                            return new PlayerCard(player.getId(), player.getName(), player.getClub(),
                                    player.getLeague(), player.getCountry(), player.getPosition(), player.getAge(),
                                    ((Number) m.get("synergy_score")).doubleValue());
                        })
                        .toList())
                .toList();

        return new ScoutResponse(hydrated.get(0), hydrated.get(1), hydrated.get(2));
    }

    private boolean hasKnownCosts(Player player) {
        return player.getMarketValue() != null
                && (player.getSalaryExpectation() != null || player.getAnnualWage() != null);
    }
}
