---
id: "ratelimitermiddleware"
name: "RateLimiterMiddleware"
type: "MODULE"
aliases: []
sources: ["apis/06_api_charge.md", "apis/09_api_rate_limits.md", "architecture/02_payment_gateway.md", "incidents/14_adr_014_async_fraud.md", "incidents/16_incident_inc_2026_02.md"]
degree: 6
---

# RateLimiterMiddleware

> **Entity Type:** `MODULE` | **Connections:** 5 outgoing, 1 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
The [[RateLimiterMiddleware]] is a middleware running inside [[PaymentGateway]] that enforces a rate limit of 1000 requests per second and per-tier burst quotas utilizing distributed token-bucket quotas stored in [[IdempotencyStore]]. When a merchant exceeds its quota, the middleware rejects the call and returns error code [[ERR-429-BURST]].

## Document Notes
- Rate limits API requests based on merchant tier.
- Middleware that runs inside PaymentGateway to enforce distributed token-bucket quotas.
- Middleware enforcing per-tier burst quotas.
- Middleware enforcing rate limits of 1000 requests per second.
- Middleware that enforces rate limits and returned error codes when exhausted.

## Knowledge Graph Relationships

### Outgoing
- **AFFECTS** -> [[ERR-429-BURST]] ([page](./err_429_burst.md)): Exceeding the burst limit returns ERR-429-BURST.
- **CALLS** -> [[ERR-429-BURST]] ([page](./err_429_burst.md)): When a merchant exceeds its burst bucket, RateLimiterMiddleware rejects the call with error code ERR-429-BURST.; That loop exhausted the merchant's RateLimiterMiddleware quota, returning ERR-429-BURST.
- **CAUSED_BY** -> [[ERR-429-BURST]] ([page](./err_429_burst.md)): RateLimiterMiddleware enforces per-tier burst quotas and emits ERR-429-BURST when limits are exceeded.
- **DEPENDS_ON** -> [[PaymentGateway]] ([page](./paymentgateway.md)): RateLimiterMiddleware runs inside PaymentGateway directly after AuthTokenService.
- **DEPENDS_ON** -> [[IdempotencyStore]] ([page](./idempotencystore.md)): RateLimiterMiddleware enforces distributed token-bucket quotas stored in IdempotencyStore.

### Incoming
- [[POST /v2/charges]] ([page](./post_v2_charges.md)) **DEPENDS_ON** -> `RateLimiterMiddleware`: Enterprise merchants breach latency ceilings during flash-sale traffic bursts near RateLimiterMiddleware limits.

## Source Documents
- `apis/06_api_charge.md`
- `apis/09_api_rate_limits.md`
- `architecture/02_payment_gateway.md`
- `incidents/14_adr_014_async_fraud.md`
- `incidents/16_incident_inc_2026_02.md`
