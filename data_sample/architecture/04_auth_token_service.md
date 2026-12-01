# AuthTokenService Specification

## Replacement of SessionCookieMiddleware
`AuthTokenService` replaces the legacy `SessionCookieMiddleware` for all API v2 integrations. `SessionCookieMiddleware` relied on long-lived stateful cookies stored in shared memory, making horizontal scaling brittle and violating `POL-SEC-01`.

## Token Lifecycle & Enforcement
- `AuthTokenService` enforces `POL-SEC-01` by issuing asymmetric RS256 JWT access tokens with a strict **15-minute** expiration (`JWT_TTL_MINUTES=15`).
- Signing keys rotate automatically every 24 hours via the JWKS endpoint consumed by `PaymentGateway`.
- Any API v2 route receiving a legacy session cookie without a valid bearer token is rejected with HTTP `401 Unauthorized` (`ERR-401-LEGACY-AUTH-BLOCKED`).

## Operational Dependencies
- `PaymentGateway` depends on `AuthTokenService` for request authentication on `POST /v2/charges`, `POST /v2/refunds`, and `POST /v2/webhooks/register`.
- `AuthTokenService` caches revoked token IDs in `IdempotencyStore` (separate Redis logical DB) to allow sub-5ms revocation checks.
