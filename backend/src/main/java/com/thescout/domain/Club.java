package com.thescout.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import org.hibernate.annotations.JdbcTypeCode;
import org.hibernate.type.SqlTypes;

import java.util.Map;

/**
 * A football club — owns the tactical profile that feeds Tower 2.
 * `tactics` holds the 18 normalized inputs (SCHEMA.md §2); the data team
 * updates this row when a club changes manager/style.
 */
@Entity
@Table(name = "clubs")
public class Club {

    @Id
    private Long id;

    private String name;

    @Column(name = "manager_name")
    private String managerName;

    private String country;
    private String league;
    private Integer division;
    private String formation;

    @JdbcTypeCode(SqlTypes.JSON)
    @Column(columnDefinition = "jsonb")
    private Map<String, Object> tactics;

    protected Club() {} // JPA

    public Long getId() { return id; }
    public String getName() { return name; }
    public String getManagerName() { return managerName; }
    public String getCountry() { return country; }
    public String getLeague() { return league; }
    public Integer getDivision() { return division; }
    public String getFormation() { return formation; }
    public Map<String, Object> getTactics() { return tactics; }
}
