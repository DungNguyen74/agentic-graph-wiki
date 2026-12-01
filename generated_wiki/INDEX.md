# RepoWiki-Graph — Auto-Generated Knowledge Wiki

> Automatically extracted from source documentation: **35 entities** and **90 typed relationships**.

Browse entities by category below. Every page contains cross-entity `[[Wikilinks]]`, directed graph edges, and source provenance.

## API (3)

| Entity | Connections | Sources | Summary |
| :--- | :---: | :---: | :--- |
| [[POST /v2/charges]] ([open](./pages/post_v2_charges.md)) | 9 | 13 | `POST /v2/charges` is an API v2 endpoint exposed by [[PaymentGateway]] to synchronously authorize and capture customer payments, utilizing r |
| [[POST /v2/refunds]] ([open](./pages/post_v2_refunds.md)) | 7 | 8 | `POST /v2/refunds` is an API v2 endpoint exposed by [[PaymentGateway]] to process full or partial merchant refunds and automated fraud rever |
| [[POST /v2/webhooks/register]] ([open](./pages/post_v2_webhooks_register.md)) | 3 | 5 | The `POST /v2/webhooks/register` API v2 endpoint allows merchants to register HTTPS callback URLs and subscribed event types for the [[Webho |

## CONFIG (6)

| Entity | Connections | Sources | Summary |
| :--- | :---: | :---: | :--- |
| [[ASYNC_FRAUD_MODE]] ([open](./pages/async_fraud_mode.md)) | 5 | 3 | Introduced via [[ADR-014]] and utilized by [[PaymentGateway]], the **ASYNC_FRAUD_MODE** configuration is a proposed feature flag designed to |
| [[CircuitBreakerConfig]] ([open](./pages/circuitbreakerconfig.md)) | 5 | 4 | `CircuitBreakerConfig` is a configuration deployed in [[WebhookDispatcher]] to isolate failing merchant queues and stop retry storms trigger |
| [[ENABLE_LEGACY_FALLBACK]] ([open](./pages/enable_legacy_fallback.md)) | 2 | 2 | `ENABLE_LEGACY_FALLBACK` is a legacy failover configuration flag previously used by [[PaymentGateway]] to route traffic to legacy infrastruc |
| [[SYNC_FRAUD_TIMEOUT_MS]] ([open](./pages/sync_fraud_timeout_ms.md)) | 2 | 4 | `SYNC_FRAUD_TIMEOUT_MS` is a configuration flag that sets a strict 120ms timeout for synchronous calls made by [[PaymentGateway]] to [[Fraud |
| [[ENABLE_LEGACY_FALLBACK=false]] ([open](./pages/enable_legacy_fallback_false.md)) | 1 | 1 | Permanently disabled legacy fallback configuration. |
| [[JWT_TTL_MINUTES=15]] ([open](./pages/jwt_ttl_minutes_15.md)) | 1 | 2 | `JWT_TTL_MINUTES=15` is a configuration flag that sets the strict maximum lifetime and expiration of JWT access tokens to 15 minutes. This p |

## DATA_STORE (3)

| Entity | Connections | Sources | Summary |
| :--- | :---: | :---: | :--- |
| [[IdempotencyStore]] ([open](./pages/idempotencystore.md)) | 11 | 9 | The `IdempotencyStore` is a Redis-backed data store used by [[PaymentGateway]], [[LedgerV2]], [[POST /v2/charges]], and [[POST /v2/refunds]] |
| [[EventBusKafka]] ([open](./pages/eventbuskafka.md)) | 7 | 7 | EventBusKafka is a durable Kafka event streaming backbone that decouples the ledger and settlement from [[WebhookDispatcher]] and [[RiskRevi |
| [[PostgresPrimary]] ([open](./pages/postgresprimary.md)) | 3 | 6 | `PostgresPrimary` is a primary ACID relational database used by [[LedgerV2]] for serializable write batches, storing double-entry ledger row |

## DECISION_ADR (2)

| Entity | Connections | Sources | Summary |
| :--- | :---: | :---: | :--- |
| [[ADR-015]] ([open](./pages/adr_015.md)) | 6 | 5 | ADR-015 is the Fail-Closed Ledger Lock architectural decision record that enforces transaction aborts and prevents duplicate charges when th |
| [[ADR-014]] ([open](./pages/adr_014.md)) | 5 | 5 | ADR-014 is an architecture decision record that proposes the [[ASYNC_FRAUD_MODE]] configuration flag to decouple `FraudEngine` scoring from  |

## ERROR_INCIDENT (6)

| Entity | Connections | Sources | Summary |
| :--- | :---: | :---: | :--- |
| [[ERR-429-BURST]] ([open](./pages/err_429_burst.md)) | 5 | 6 | `ERR-429-BURST` is an error code emitted by [[RateLimiterMiddleware]] when a merchant webhook server calls back at high volume, exceeding th |
| [[INC-2025-09]] ([open](./pages/inc_2025_09.md)) | 4 | 3 | INC-2025-09 is an error incident caused by [[LegacyLedger]] limitations that resulted in 412 duplicate customer charges over an 18-minute wi |
| [[INC-2026-02]] ([open](./pages/inc_2026_02.md)) | 4 | 3 | `INC-2026-02` was an operational incident (Webhook Storm) caused by unthrottled merchant callback servers storming retries on `POST /v2/char |
| [[ERR-401-LEGACY-AUTH-BLOCKED]] ([open](./pages/err_401_legacy_auth_blocked.md)) | 2 | 3 | `ERR-401-LEGACY-AUTH-BLOCKED` is an HTTP 401 Unauthorized error returned when a caller presents legacy session credentials or attempts to us |
| [[ERR-409-SETTLEMENT-LOCK]] ([open](./pages/err_409_settlement_lock.md)) | 2 | 2 | `ERR-409-SETTLEMENT-LOCK` is an error code returned when a charge is locked inside a settlement batch window, representing a collision with  |
| [[ERR-503-IDEM-UNAVAILABLE]] ([open](./pages/err_503_idem_unavailable.md)) | 2 | 3 | `ERR-503-IDEM-UNAVAILABLE` is an error code returned when the [[IdempotencyStore]] is unavailable, returns an indeterminate lock state, or w |

## MODULE (10)

| Entity | Connections | Sources | Summary |
| :--- | :---: | :---: | :--- |
| [[PaymentGateway]] ([open](./pages/paymentgateway.md)) | 18 | 10 | [[PaymentGateway]] is an edge orchestration service that handles merchant payment API traffic via [[POST /v2/charges]] and [[POST /v2/refund |
| [[LedgerV2]] ([open](./pages/ledgerv2.md)) | 11 | 9 | LedgerV2 is an immutable double-entry ledger module backed by [[PostgresPrimary]] and guarded by [[IdempotencyStore]] that officially replac |
| [[WebhookDispatcher]] ([open](./pages/webhookdispatcher.md)) | 9 | 7 | WebhookDispatcher is an outbound delivery service that consumes asynchronous events from [[EventBusKafka]] to securely dispatch signed HTTPS |
| [[AuthTokenService]] ([open](./pages/authtokenservice.md)) | 7 | 7 | The **AuthTokenService** is an authentication module that issues and validates asymmetric RS256 JWT bearer tokens for API v2 integrations, r |
| [[FraudEngine]] ([open](./pages/fraudengine.md)) | 6 | 7 | FraudEngine is a real-time, synchronous risk evaluation service called by [[PaymentGateway]] and [[POST /v2/charges]] to assess transaction  |
| [[RateLimiterMiddleware]] ([open](./pages/ratelimitermiddleware.md)) | 6 | 5 | The [[RateLimiterMiddleware]] is a middleware running inside [[PaymentGateway]] that enforces a rate limit of 1000 requests per second and p |
| [[LegacyLedger]] ([open](./pages/legacyledger.md)) | 4 | 3 | LegacyLedger is a deprecated legacy ledger module that suffered from single-table lock contention and a lack of native idempotency constrain |
| [[SessionCookieMiddleware]] ([open](./pages/sessioncookiemiddleware.md)) | 4 | 3 | `SessionCookieMiddleware` is a deprecated legacy middleware relying on stateful cookies stored in shared memory that violates [[POL-SEC-01]] |
| [[SettlementWorker]] ([open](./pages/settlementworker.md)) | 4 | 4 | [[SettlementWorker]] is a batch settlement daemon that aggregates and consumes committed ledger entries from [[EventBusKafka]] during 6-hour |
| [[RiskReviewQueue]] ([open](./pages/riskreviewqueue.md)) | 2 | 3 | The `RiskReviewQueue` is a post-settlement processing module that handles high-value refund approvals and manages refunds when entries are l |

## POLICY (5)

| Entity | Connections | Sources | Summary |
| :--- | :---: | :---: | :--- |
| [[POL-FRD-02]] ([open](./pages/pol_frd_02.md)) | 6 | 6 | POL-FRD-02 is a mandatory risk governance policy enforced by [[FraudEngine]] across all payment flows touching [[POST /v2/charges]] and [[Le |
| [[POL-SEC-01]] ([open](./pages/pol_sec_01.md)) | 6 | 6 | **POL-SEC-01** is a security policy enforced by [[AuthTokenService]] that mandates short-lived asymmetric RS256 JWT bearer tokens with a max |
| [[POL-COMP-03]] ([open](./pages/pol_comp_03.md)) | 4 | 4 | POL-COMP-03 is a compliance policy that governs regulatory retention periods for financial records and operational caches across the NovaPay |
| [[POL-SLA-01]] ([open](./pages/pol_sla_01.md)) | 4 | 6 | **POL-SLA-01** is a service level agreement policy protected by [[ADR-014]] and targeted by [[ASYNC_FRAUD_MODE]] that defines contractual la |
| [[POL-SEC-02]] ([open](./pages/pol_sec_02.md)) | 3 | 3 | POL-SEC-02 is a security policy enforcing that all callback URLs processed by [[POST /v2/webhooks/register]] must use TLS 1.2+ (HTTPS). Addi |
