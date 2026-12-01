# PaymentGateway Architecture

## Overview
`PaymentGateway` is the edge orchestration service handling all merchant payment API traffic, including `POST /v2/charges` and `POST /v2/refunds`.

## Upstream Dependencies
Every inbound HTTP request passes through two mandatory middleware components:
1. `AuthTokenService` validates short-lived JWT bearer tokens in compliance with `POL-SEC-01`.
2. `RateLimiterMiddleware` enforces per-tier burst quotas and emits `ERR-429-BURST` when limits are exceeded.

## Downstream Call Chain
During a standard charge request (`POST /v2/charges`):
1. `PaymentGateway` checks `IdempotencyStore` using the `X-Idempotency-Key` header.
2. `PaymentGateway` calls `FraudEngine` synchronously with a strict timeout controlled by `SYNC_FRAUD_TIMEOUT_MS` (default: `120ms`).
3. Once `FraudEngine` approves the transaction, `PaymentGateway` calls `LedgerV2` to commit the double-entry debit/credit record.

## Configuration Flags
- `SYNC_FRAUD_TIMEOUT_MS`: Default `120ms`. If exceeded, `PaymentGateway` fails closed with HTTP `503` unless `ASYNC_FRAUD_MODE` is enabled.
- `ASYNC_FRAUD_MODE`: Proposed feature flag under `ADR-014` that bypasses synchronous `FraudEngine` scoring for Enterprise merchants to meet `POL-SLA-01`. Currently blocked from production rollout due to its direct conflict with `POL-FRD-02`.
- `ENABLE_LEGACY_FALLBACK`: Permanently set to `false` after `INC-2025-09` and `ADR-015`.
