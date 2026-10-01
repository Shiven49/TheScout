package com.thescout.dto;

/** Flat club row — the frontend builds its country->league->club cascade from a list of these. */
public record ClubDto(
        Long id,
        String name,
        String managerName,
        String country,
        String league,
        Integer division,
        String formation
) {}
