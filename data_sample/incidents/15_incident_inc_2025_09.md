# Incident Postmortem: INC-2025-09 (Duplicate Merchant Charges) & ADR-015

## Summary
On September 14, 2025, `INC-2025-09` resulted in 412 duplicate customer charges across `POST /v2/charges` over an 18-minute window.

## Root Cause Chain
1. `IdempotencyStore` (Redis) was misconfigured with `allkeys-lru` instead of `noeviction`, causing active `X-Idempotency-Key` records to be evicted before the 24-hour TTL mandated by `POL-COMP-03`.
2. When Redis memory pressure spiked, `PaymentGateway` triggered its legacy failover flag `ENABLE_LEGACY_FALLBACK=true` and routed retries to `LegacyLedger`, which lacked unique idempotency constraints.
3. Client retries executed against both `LedgerV2` and `LegacyLedger`, producing duplicate debits.

## Remediation: ADR-015 (Fail-Closed Ledger Lock)
`INC-2025-09` was mitigated by ratifying **`ADR-015` (Fail-Closed Ledger Lock)**:
- Permanently disabled `ENABLE_LEGACY_FALLBACK=false` and decommissioned `LegacyLedger`.
- Enforced `noeviction` on `IdempotencyStore` to honor `POL-COMP-03`.
- Updated `LedgerV2` and `PaymentGateway` to fail closed with `ERR-503-IDEM-UNAVAILABLE` whenever `IdempotencyStore` is unavailable or returns an indeterminate lock state.
