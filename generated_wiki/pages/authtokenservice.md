---
id: "authtokenservice"
name: "AuthTokenService"
type: "MODULE"
aliases: []
sources: ["apis/06_api_charge.md", "apis/07_api_refund.md", "apis/08_api_merchant_webhooks.md", "apis/09_api_rate_limits.md", "architecture/02_payment_gateway.md", "architecture/04_auth_token_service.md", "policies/10_policy_security_auth.md"]
degree: 7
---

# AuthTokenService

> **Entity Type:** `MODULE` | **Connections:** 5 outgoing, 2 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
The **AuthTokenService** is an authentication module that issues and validates asymmetric RS256 JWT bearer tokens for API v2 integrations, replacing [[SessionCookieMiddleware]] while strictly enforcing [[POL-SEC-01]] and returning [[ERR-401-LEGACY-AUTH-BLOCKED]] for legacy credentials. Operating immediately before [[RateLimiterMiddleware]], the service caches revoked token IDs in [[IdempotencyStore]] and enforces a 15-minute expiration via [[JWT_TTL_MINUTES=15]]. It provides core authentication for webhook registration endpoints and is utilized by [[PaymentGateway]].

## Document Notes
- Validates the Authorization header under POL-SEC-01.
- Verifies valid JWTs for API authentication.
- Provides authentication for the webhook registration endpoint.
- Authentication service that runs immediately before RateLimiterMiddleware.
- Middleware validating short-lived JWT bearer tokens.
- Replaces legacy session cookies with asymmetric RS256 JWT access tokens for API v2 integrations.
- Service that issues RS256 JWT bearer tokens and enforces POL-SEC-01.

## Knowledge Graph Relationships

### Outgoing
- **ENFORCES** -> [[POL-SEC-01]] ([page](./pol_sec_01.md)): Authorization: Bearer <jwt> validated by AuthTokenService under POL-SEC-01.; AuthTokenService validates short-lived JWT bearer tokens in compliance with POL-SEC-01.; AuthTokenService enforces POL-SEC-01 by issuing asymmetric RS256 JWT access tokens.; AuthTokenService enforces POL-SEC-01 and returns ERR-401-LEGACY-AUTH-BLOCKED whenever legacy session credentials are presented.
- **REPLACES** -> [[SessionCookieMiddleware]] ([page](./sessioncookiemiddleware.md)): AuthTokenService replaces the legacy SessionCookieMiddleware for all API v2 integrations.
- **USES_CONFIG** -> [[JWT_TTL_MINUTES=15]] ([page](./jwt_ttl_minutes_15.md)): AuthTokenService enforces strict 15-minute expiration via JWT_TTL_MINUTES=15.; AuthTokenService issues JWT tokens with a maximum lifetime of 15 minutes (JWT_TTL_MINUTES=15).
- **USES_CONFIG** -> [[IdempotencyStore]] ([page](./idempotencystore.md)): AuthTokenService caches revoked token IDs in IdempotencyStore to allow sub-5ms revocation checks.
- **CALLS** -> [[ERR-401-LEGACY-AUTH-BLOCKED]] ([page](./err_401_legacy_auth_blocked.md)): AuthTokenService enforces POL-SEC-01 and returns ERR-401-LEGACY-AUTH-BLOCKED whenever legacy session credentials are presented.

### Incoming
- [[PaymentGateway]] ([page](./paymentgateway.md)) **CALLS** -> `AuthTokenService`: Requires a valid JWT verified by AuthTokenService (POL-SEC-01).
- [[PaymentGateway]] ([page](./paymentgateway.md)) **DEPENDS_ON** -> `AuthTokenService`: PaymentGateway depends on AuthTokenService for request authentication.

## Source Documents
- `apis/06_api_charge.md`
- `apis/07_api_refund.md`
- `apis/08_api_merchant_webhooks.md`
- `apis/09_api_rate_limits.md`
- `architecture/02_payment_gateway.md`
- `architecture/04_auth_token_service.md`
- `policies/10_policy_security_auth.md`
