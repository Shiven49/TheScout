package com.thescout.controller;

import com.thescout.dto.ScoutRequest;
import com.thescout.dto.ScoutResponse;
import com.thescout.service.scouting.ScoutService;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * Entry point for "Run Scout". Validates the payload, then delegates to
 * ScoutService (TCO check -> Redis cache -> ML service -> hydration).
 */
@RestController
@RequestMapping("/api/scout")
public class ScoutController {

    private final ScoutService scoutService;

    public ScoutController(ScoutService scoutService) {
        this.scoutService = scoutService;
    }

    @PostMapping
    public ScoutResponse runScout(@Valid @RequestBody ScoutRequest request) {
        return scoutService.run(request);
    }
}
