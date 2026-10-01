package com.thescout.client;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.function.client.WebClient;
import org.springframework.web.reactive.function.client.WebClientRequestException;
import org.springframework.web.reactive.function.client.WebClientResponseException;
import org.springframework.web.server.ResponseStatusException;
import reactor.core.Exceptions;

import java.time.Duration;
import java.util.Map;
import java.util.concurrent.TimeoutException;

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
        try {
            Map<String, Object> response = webClient.post()
                    .uri("/api/v1/scout")
                    .bodyValue(payload)
                    .retrieve()
                    .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {})
                    .timeout(timeout)
                    .block(); // sync by design — see ARCHITECTURE.md decision table
            if (response == null) {
                throw new ResponseStatusException(
                        HttpStatus.BAD_GATEWAY, "ML service returned an empty response");
            }
            return response;
        } catch (WebClientResponseException ex) {
            throw new ResponseStatusException(
                    HttpStatus.BAD_GATEWAY, "ML service returned an error", ex);
        } catch (WebClientRequestException ex) {
            throw new ResponseStatusException(
                    HttpStatus.SERVICE_UNAVAILABLE, "ML service is unavailable", ex);
        } catch (RuntimeException ex) {
            if (Exceptions.unwrap(ex) instanceof TimeoutException) {
                throw new ResponseStatusException(
                        HttpStatus.GATEWAY_TIMEOUT, "ML service timed out", ex);
            }
            throw ex;
        }
    }
}
