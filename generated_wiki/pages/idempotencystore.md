---
id: "idempotencystore"
name: "IdempotencyStore"
type: "DATA_STORE"
aliases: ["Redis"]
sources: ["apis/06_api_charge.md", "apis/07_api_refund.md", "apis/09_api_rate_limits.md", "architecture/01_system_overview.md", "architecture/02_payment_gateway.md", "architecture/03_ledger_v2_migration.md", "architecture/04_auth_token_service.md", "incidents/15_incident_inc_2025_09.md", "policies/13_policy_data_retention.md"]
degree: 11
---

# IdempotencyStore

> **Entity Type:** `DATA_STORE` | **Connections:** 2 outgoing, 9 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
The `IdempotencyStore` is a Redis-backed data store used by [[PaymentGateway]], [[LedgerV2]], [[POST /v2/charges]], and [[POST /v2/refunds]] to maintain unique deduplication keys with a fixed 24-hour TTL, enforcing [[POL-COMP-03]]. It also supports [[RateLimiterMiddleware]] for distributed token-bucket quotas and [[AuthTokenService]] for caching revoked token IDs. Any unavailability of the store triggers [[ERR-503-IDEM-UNAVAILABLE]], causing [[PaymentGateway]] and [[LedgerV2]] to fail closed.

## Document Notes
- Stores mandatory unique idempotency keys for 24 hours.
- Stores unique X-Idempotency-Key values.
- Redis-backed store used to keep distributed token-bucket quotas.
- Redis-backed deduplication cache enforcing exactly-once charge execution with a fixed 24-hour TTL.
- Store checked by PaymentGateway using the X-Idempotency-Key header.
- Redis-based store used to verify request hashes before writing new journal entries.
- A separate Redis logical DB used by AuthTokenService to cache revoked token IDs.
- Redis data store used for idempotency keys, misconfigured with allkeys-lru.
- Redis-based store maintaining request deduplication keys with a fixed 24-hour TTL.

## Knowledge Graph Relationships

### Outgoing
- **ENFORCES** -> [[POL-COMP-03]] ([page](./pol_comp_03.md)): Key stored in IdempotencyStore for 24 hours (POL-COMP-03).; IdempotencyStore records were evicted before the 24-hour TTL mandated by POL-COMP-03.
- **AFFECTS** -> [[ERR-503-IDEM-UNAVAILABLE]] ([page](./err_503_idem_unavailable.md)): IdempotencyStore unavailable triggers ERR-503-IDEM-UNAVAILABLE.

### Incoming
- [[POST /v2/charges]] ([page](./post_v2_charges.md)) **DEPENDS_ON** -> `IdempotencyStore`: X-Idempotency-Key mandatory unique key stored in IdempotencyStore.; POST /v2/charges uses request deduplication keys stored in IdempotencyStore.
- [[PaymentGateway]] ([page](./paymentgateway.md)) **DEPENDS_ON** -> `IdempotencyStore`: Requires a unique X-Idempotency-Key stored in IdempotencyStore.; Updated LedgerV2 and PaymentGateway to fail closed whenever IdempotencyStore is unavailable.
- [[PaymentGateway]] ([page](./paymentgateway.md)) **CALLS** -> `IdempotencyStore`: PaymentGateway checks IdempotencyStore using the X-Idempotency-Key header.
- [[RateLimiterMiddleware]] ([page](./ratelimitermiddleware.md)) **DEPENDS_ON** -> `IdempotencyStore`: RateLimiterMiddleware enforces distributed token-bucket quotas stored in IdempotencyStore.
- [[LedgerV2]] ([page](./ledgerv2.md)) **DEPENDS_ON** -> `IdempotencyStore`: LedgerV2 is guarded by IdempotencyStore.; Before writing a new journal entry, LedgerV2 verifies the request hash in IdempotencyStore.; Updated LedgerV2 and PaymentGateway to fail closed whenever IdempotencyStore is unavailable.
- [[AuthTokenService]] ([page](./authtokenservice.md)) **USES_CONFIG** -> `IdempotencyStore`: AuthTokenService caches revoked token IDs in IdempotencyStore to allow sub-5ms revocation checks.
- [[POL-COMP-03]] ([page](./pol_comp_03.md)) **ENFORCES** -> `IdempotencyStore`: POL-COMP-03 governs operational caches and TTL rules for IdempotencyStore.
- [[POST /v2/refunds]] ([page](./post_v2_refunds.md)) **DEPENDS_ON** -> `IdempotencyStore`: POST /v2/refunds uses request deduplication keys stored in IdempotencyStore.
- [[ADR-015]] ([page](./adr_015.md)) **AFFECTS** -> `IdempotencyStore`: Under ADR-015, IdempotencyStore must use noeviction memory policy.

## Source Documents
- `apis/06_api_charge.md`
- `apis/07_api_refund.md`
- `apis/09_api_rate_limits.md`
- `architecture/01_system_overview.md`
- `architecture/02_payment_gateway.md`
- `architecture/03_ledger_v2_migration.md`
- `architecture/04_auth_token_service.md`
- `incidents/15_incident_inc_2025_09.md`
- `policies/13_policy_data_retention.md`
