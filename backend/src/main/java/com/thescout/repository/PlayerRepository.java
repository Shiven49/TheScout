package com.thescout.repository;

import com.thescout.domain.Player;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Collection;
import java.util.List;

public interface PlayerRepository extends JpaRepository<Player, Long> {

    /**
     * Batch hydration for step 7 of the request lifecycle — one IN-clause
     * query, not per-player lookups (avoids N+1).
     */
    List<Player> findAllByIdIn(Collection<Long> ids);
}
