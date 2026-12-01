# WebhookDispatcher & Delivery Resilience

## Role in Platform
`WebhookDispatcher` subscribes to `EventBusKafka` topics (`ledger.entry.committed`, `settlement.batch.completed`, `refund.approved`) and delivers signed HTTP POST callbacks to merchant endpoints registered via `POST /v2/webhooks/register`.

## Security Signing
Every outbound webhook payload is signed with HMAC-SHA256 in the `X-NovaPay-Signature` header, enforcing `POL-SEC-02`. Unsigned webhooks or weak SHA-1 signatures are prohibited.

## Retry Policy & Circuit Breaker
Following `INC-2026-02` (Webhook Storm), `WebhookDispatcher` was hardened with `CircuitBreakerConfig`:
- **Exponential Backoff**: Retries wait `2s, 4s, 8s, 16s, 32s` with full jitter (maximum 5 attempts).
- **Per-Merchant Circuit Breaker (`CircuitBreakerConfig`)**: Opens for `300 seconds` if a merchant endpoint returns >= 50% `5xx` or `429` errors across 20 consecutive deliveries, preventing retry amplification loops triggered by `ERR-429-BURST`.
- Dead-lettered webhooks are archived in `PostgresPrimary` for 30 days for manual replay.
