# API Rate Limiting & Burst Protection

## RateLimiterMiddleware
`RateLimiterMiddleware` runs inside `PaymentGateway` directly after `AuthTokenService` and enforces distributed token-bucket quotas stored in `IdempotencyStore` (Redis).

## Quotas by Merchant Tier
- **SMB Tier**: `100 requests/second` sustained, burst capacity `150`.
- **Enterprise Tier**: `1,000 requests/second` sustained, burst capacity `1,500`.
- **Webhook Registration (`POST /v2/webhooks/register`)**: `10 requests/minute` per merchant.

## Burst Error Behavior (`ERR-429-BURST`)
When a merchant exceeds its burst bucket, `RateLimiterMiddleware` rejects the call with HTTP `429 Too Many Requests` and error code `ERR-429-BURST` plus a `Retry-After` header.

## Known Operational Interactions
- During `INC-2026-02`, unthrottled merchant callback servers re-queried `POST /v2/charges` immediately upon receiving webhooks, triggering `ERR-429-BURST` and causing `WebhookDispatcher` to storm retries until `CircuitBreakerConfig` was introduced.
- Enterprise merchants operating near `1,000 req/s` also experience elevated `FraudEngine` tail latency, which motivated `ADR-014` (`ASYNC_FRAUD_MODE`) to protect `POL-SLA-01`.
