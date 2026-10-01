package com.thescout.client;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.function.client.WebClient;

import java.time.Duration;
import java.util.Map;

/**
 * Synchronous WebClient -> FastAPI ML service (ARCHITECTURE.md §3 step 3b).
 * Only called on cache misses, so synchronous is fine for MVP scope.
 */
@Component
public class MlServiceClient {

    private final WebClient webClient;
    private final Duration timeout;

    public MlServiceClient(
            @Value("${ml-service.base-url}") String baseUrl,
            @Value("${ml-service.timeout-ms:5000}") long timeoutMs) {
        this.webClient = WebClient.builder().baseUrl(baseUrl).build();
        this.timeout = Duration.ofMillis(timeoutMs);
    }

    /** Posts club profile + position + constraints to POST /api/v1/scout. */
    public Map<String, Object> scout(Map<String, Object> payload) {
        return webClient.post()
                .uri("/api/v1/scout")
                .bodyValue(payload)
                .retrieve()
                .bodyToMono(Map.class)
                .block(timeout); // sync by design — see ARCHITECTURE.md decision table
    }
}
