# Security Policy: Authentication & Webhook Signing (POL-SEC-01 & POL-SEC-02)

## POL-SEC-01: Short-Lived Token Authentication
`POL-SEC-01` mandates that all NovaPay API v2 endpoints (`POST /v2/charges`, `POST /v2/refunds`, `POST /v2/webhooks/register`) authenticate callers strictly via asymmetric RS256 JWT bearer tokens issued by `AuthTokenService` with a maximum lifetime of **15 minutes** (`JWT_TTL_MINUTES=15`).
- Stateful session cookies via `SessionCookieMiddleware` are explicitly forbidden on API v2.
- `AuthTokenService` enforces `POL-SEC-01` and returns `ERR-401-LEGACY-AUTH-BLOCKED` whenever legacy session credentials are presented.

## POL-SEC-02: Mandatory Webhook Signature Verification
`POL-SEC-02` mandates that every outbound callback sent by `WebhookDispatcher` must traverse HTTPS (TLS 1.2+) and include an HMAC-SHA256 signature in the `X-NovaPay-Signature` header.
- Registration of non-HTTPS URLs on `POST /v2/webhooks/register` is blocked.
- Signing secrets must be rotated at least every 90 days.
