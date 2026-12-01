# API Contract: POST /v2/charges

## Endpoint Summary
`POST /v2/charges` is exposed by `PaymentGateway` to authorize and capture a customer payment in a single synchronous request.

## Required Headers
- `Authorization: Bearer <jwt>` — Validated by `AuthTokenService` under `POL-SEC-01`.
- `X-Idempotency-Key: <uuid-v4>` — Mandatory unique key stored in `IdempotencyStore` for 24 hours (`POL-COMP-03`) to prevent duplicate billing.

## Execution Rules & Policies
- Rate limited by `RateLimiterMiddleware` (SMB: 100 req/s, Enterprise: 1,000 req/s). Exceeding the burst limit returns `ERR-429-BURST`.
- Transactions with `amount_usd > 500` MUST complete synchronous risk evaluation by `FraudEngine` before `LedgerV2` writes the debit record, as mandated by `POL-FRD-02`.
- Enterprise tier merchants are covered by `POL-SLA-01`, requiring P99 end-to-end latency below `250ms`.

## Error Codes
- `ERR-401-LEGACY-AUTH-BLOCKED`: Caller attempted to use deprecated `SessionCookieMiddleware`.
- `ERR-429-BURST`: Merchant exceeded `RateLimiterMiddleware` token bucket.
- `ERR-503-IDEM-UNAVAILABLE`: `IdempotencyStore` unavailable; fail-closed per `ADR-015`.
