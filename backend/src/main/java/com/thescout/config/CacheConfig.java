package com.thescout.config;

import org.springframework.context.annotation.Configuration;

/**
 * Redis cache configuration. `spring.cache.redis.time-to-live` in
 * application.yml covers the basics; add a custom RedisCacheManager bean here
 * only if per-cache TTLs or serialization tweaks become necessary.
 */
@Configuration
public class CacheConfig {
    // TODO: custom cache key generator hashing tactics+constraints into
    // short deterministic keys like req:press0.8:line0.6:budg40M
}
