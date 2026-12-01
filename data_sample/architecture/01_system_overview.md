# NovaPay Core Platform — System Overview

## Purpose
NovaPay Core Platform processes card and wallet payments for SMB and Enterprise merchants across Southeast Asia. The platform separates ingress authentication, real-time fraud evaluation, double-entry ledger recording, asynchronous settlement, and merchant notifications into loosely coupled microservices.

## Core Services
- **PaymentGateway**: Public ingress orchestrator that exposes charge and refund endpoints. It depends on `AuthTokenService` and `RateLimiterMiddleware` before invoking downstream processors.
- **FraudEngine**: Real-time risk scoring engine evaluating velocity, device fingerprints, and transaction amount thresholds under `POL-FRD-02`.
- **LedgerV2**: Double-entry immutable ledger backed by `PostgresPrimary` and guarded by `IdempotencyStore` (Redis Cluster). `LedgerV2` replaces the deprecated `LegacyLedger`.
- **SettlementWorker**: Batch settlement daemon that aggregates cleared ledger entries every 6 hours and publishes settlement completion events to `EventBusKafka`.
- **WebhookDispatcher**: Outbound delivery service consuming `EventBusKafka` events to notify merchants with signed HTTP callbacks.

## Shared Infrastructure
- **PostgresPrimary**: Primary ACID relational database storing double-entry ledger rows and 7-year compliance audit trails (`POL-COMP-03`).
- **IdempotencyStore**: Redis-backed deduplication cache enforcing exactly-once charge execution with a fixed 24-hour TTL.
- **EventBusKafka**: Durable event streaming backbone decoupling `LedgerV2` and `SettlementWorker` from `WebhookDispatcher` and `RiskReviewQueue`.
