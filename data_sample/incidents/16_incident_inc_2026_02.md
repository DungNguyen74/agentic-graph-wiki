# Incident Postmortem: INC-2026-02 (Webhook Delivery Storm)

## Summary
On February 8, 2026, `INC-2026-02` caused a 40-minute delivery backlog in `WebhookDispatcher` and elevated `EventBusKafka` consumer lag across all merchants.

## Root Cause Chain
1. A major Enterprise merchant's webhook receiver experienced a bug that synchronously invoked `POST /v2/charges` status checks in a tight loop upon receiving each webhook.
2. That loop exhausted the merchant's `RateLimiterMiddleware` quota (`1,000 req/s`), returning `ERR-429-BURST`, which caused the merchant's webhook endpoint to return HTTP `429` and `503` back to `WebhookDispatcher`.
3. `WebhookDispatcher` previously used immediate fixed-interval retries without jitter or per-tenant isolation, amplifying traffic by 12x and starving shared worker threads.

## Mitigation: CircuitBreakerConfig
`INC-2026-02` was mitigated by deploying **`CircuitBreakerConfig`** in `WebhookDispatcher`:
- Added exponential backoff (`2s` to `32s`) with full jitter and a 5-attempt cap.
- Enabled per-merchant circuit breaking (`300s` open window after >= 50% `5xx`/`429` over 20 deliveries) so a single noisy merchant encountering `ERR-429-BURST` cannot degrade platform-wide webhook delivery.
