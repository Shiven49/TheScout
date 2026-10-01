package com.thescout.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

import java.math.BigDecimal;

/**
 * Relational player metadata. The `embedding` vector(50) and `attributes` JSONB
 * columns are intentionally not mapped here — vector work lives in the Python
 * service; Java only hydrates IDs into display DTOs.
 * TODO: add hibernate-vector mapping if embeddings are ever needed in Java.
 */
@Entity
@Table(name = "players")
public class Player {

    @Id
    private Long id;

    private String name;
    private String club;
    private String position;

    @Column(name = "position_code")
    private String positionCode;

    private String country;   // league country — display/filter, not nationality
    private String league;
    private Integer division;

    @Column(name = "club_id")
    private Long clubId;

    private Integer age;

    @Column(name = "market_value")
    private BigDecimal marketValue;

    @Column(name = "annual_wage")
    private BigDecimal annualWage;

    @Column(name = "contract_years_remaining")
    private Integer contractYearsRemaining;

    @Column(name = "salary_expectation")
    private BigDecimal salaryExpectation;

    @Column(name = "nationality_non_eu")
    private Boolean nationalityNonEu;

    @Column(name = "potential_ability")
    private Double potentialAbility;

    protected Player() {} // JPA

    public Long getId() { return id; }
    public String getName() { return name; }
    public String getClub() { return club; }
    public String getPosition() { return position; }
    public String getPositionCode() { return positionCode; }
    public String getCountry() { return country; }
    public String getLeague() { return league; }
    public Integer getDivision() { return division; }
    public Long getClubId() { return clubId; }
    public Integer getAge() { return age; }
    public BigDecimal getMarketValue() { return marketValue; }
    public BigDecimal getAnnualWage() { return annualWage; }
    public Integer getContractYearsRemaining() { return contractYearsRemaining; }
    public BigDecimal getSalaryExpectation() { return salaryExpectation; }
    public Boolean getNationalityNonEu() { return nationalityNonEu; }
    public Double getPotentialAbility() { return potentialAbility; }
}
