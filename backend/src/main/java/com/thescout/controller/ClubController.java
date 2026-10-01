package com.thescout.controller;

import com.thescout.dto.ClubDto;
import com.thescout.repository.ClubRepository;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/** Serves the country->league->club cascade data. Top-flight (division=1) only. */
@RestController
@RequestMapping("/api/clubs")
public class ClubController {

    private final ClubRepository clubRepository;

    public ClubController(ClubRepository clubRepository) {
        this.clubRepository = clubRepository;
    }

    @GetMapping
    public List<ClubDto> list() {
        return clubRepository
                .findAllByDivisionOrderByCountryAscLeagueAscNameAsc(1)
                .stream()
                .map(c -> new ClubDto(c.getId(), c.getName(), c.getManagerName(),
                        c.getCountry(), c.getLeague(), c.getDivision(), c.getFormation()))
                .toList();
    }
}
