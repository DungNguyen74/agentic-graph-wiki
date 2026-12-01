# API Contract: POST /v2/webhooks/register

## Endpoint Summary
`POST /v2/webhooks/register` allows merchants to register HTTPS callback URLs and subscribed event types for `WebhookDispatcher`.

## Security Requirements
- Authenticated by `AuthTokenService` (`POL-SEC-01`).
- Enforces `POL-SEC-02`: the callback URL must use TLS 1.2+ (`https://`), and NovaPay generates a 256-bit signing secret used by `WebhookDispatcher` to attach HMAC-SHA256 `X-NovaPay-Signature` headers.
- Plain HTTP callback URLs are rejected with `400 Bad Request`.

## Delivery Behavior
Registered endpoints receive asynchronous events consumed from `EventBusKafka` by `WebhookDispatcher`. If a merchant's webhook server synchronously calls back into `POST /v2/charges` or `POST /v2/refunds` at high volume and hits `ERR-429-BURST`, `CircuitBreakerConfig` isolates the failing merchant queue so other tenants remain unaffected.
