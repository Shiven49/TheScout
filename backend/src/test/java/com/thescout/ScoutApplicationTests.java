package com.thescout;

import com.thescout.service.finance.TcoCalculator;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertNotNull;

/**
 * Unit tests here run without a Spring context or DB. Integration tests that
 * need Postgres/Redis should use @SpringBootTest with Testcontainers.
 */
class ScoutApplicationTests {

    @Test
    void tcoCalculatorInstantiates() {
        assertNotNull(new TcoCalculator());
    }
}
