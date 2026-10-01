package com.thescout.repository;

import com.thescout.domain.Club;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface ClubRepository extends JpaRepository<Club, Long> {

    /** Powers the cascading dropdowns — top-flight only for current scope. */
    List<Club> findAllByDivisionOrderByCountryAscLeagueAscNameAsc(Integer division);
}
