---
id: "err_429_burst"
name: "ERR-429-BURST"
type: "ERROR_INCIDENT"
aliases: []
sources: ["apis/06_api_charge.md", "apis/08_api_merchant_webhooks.md", "apis/09_api_rate_limits.md", "architecture/02_payment_gateway.md", "architecture/05_webhook_dispatcher.md", "incidents/16_incident_inc_2026_02.md"]
degree: 5
---

# ERR-429-BURST

> **Entity Type:** `ERROR_INCIDENT` | **Connections:** 1 outgoing, 4 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
`ERR-429-BURST` is an error code emitted by [[RateLimiterMiddleware]] when a merchant webhook server calls back at high volume, exceeding the rate limiter token bucket, burst bucket, or per-tier burst quotas. This exhaustion triggers retry amplification loops, which cause [[CircuitBreakerConfig]] to isolate the failing merchant queue.

## Document Notes
- Error returned when a merchant exceeds the rate limiter token bucket limit.
- Error code triggered when a merchant webhook server calls back at high volume.
- Error code returned when a merchant exceeds its burst bucket.
- Error code emitted when rate limiter burst quotas are exceeded.
- Error code triggering retry amplification loops.
- Error code returned when the merchant rate limiter quota was exhausted.

## Knowledge Graph Relationships

### Outgoing
- **AFFECTS** -> [[CircuitBreakerConfig]] ([page](./circuitbreakerconfig.md)): High volume hitting ERR-429-BURST causes CircuitBreakerConfig to isolate the failing merchant queue.

### Incoming
- [[RateLimiterMiddleware]] ([page](./ratelimitermiddleware.md)) **AFFECTS** -> `ERR-429-BURST`: Exceeding the burst limit returns ERR-429-BURST.
- [[RateLimiterMiddleware]] ([page](./ratelimitermiddleware.md)) **CALLS** -> `ERR-429-BURST`: When a merchant exceeds its burst bucket, RateLimiterMiddleware rejects the call with error code ERR-429-BURST.; That loop exhausted the merchant's RateLimiterMiddleware quota, returning ERR-429-BURST.
- [[RateLimiterMiddleware]] ([page](./ratelimitermiddleware.md)) **CAUSED_BY** -> `ERR-429-BURST`: RateLimiterMiddleware enforces per-tier burst quotas and emits ERR-429-BURST when limits are exceeded.
- [[CircuitBreakerConfig]] ([page](./circuitbreakerconfig.md)) **MITIGATED_BY** -> `ERR-429-BURST`: Per-merchant circuit breaker prevents retry amplification loops triggered by ERR-429-BURST.

## Source Documents
- `apis/06_api_charge.md`
- `apis/08_api_merchant_webhooks.md`
- `apis/09_api_rate_limits.md`
- `architecture/02_payment_gateway.md`
- `architecture/05_webhook_dispatcher.md`
- `incidents/16_incident_inc_2026_02.md`
