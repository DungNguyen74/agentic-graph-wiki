---
id: "eventbuskafka"
name: "EventBusKafka"
type: "DATA_STORE"
aliases: []
sources: ["apis/07_api_refund.md", "apis/08_api_merchant_webhooks.md", "architecture/01_system_overview.md", "architecture/03_ledger_v2_migration.md", "architecture/05_webhook_dispatcher.md", "incidents/14_adr_014_async_fraud.md", "incidents/16_incident_inc_2026_02.md"]
degree: 7
---

# EventBusKafka

> **Entity Type:** `DATA_STORE` | **Connections:** 1 outgoing, 6 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
EventBusKafka is a durable Kafka event streaming backbone that decouples the ledger and settlement from [[WebhookDispatcher]] and [[RiskReviewQueue]], providing topics for ledger entries, settlement batches, and refund approvals. It receives `ledger.entry.committed` events emitted by [[LedgerV2]], enqueues refund payloads into [[RiskReviewQueue]], and supports consumers such as [[SettlementWorker]] and [[WebhookDispatcher]]. During incident [[INC-2026-02]], the event bus experienced elevated consumer lag across all merchants.

## Document Notes
- Event bus used to enqueue refund payloads into the risk review queue.
- Kafka event bus used for consuming asynchronous events.
- Durable event streaming backbone decoupling ledger and settlement from webhook dispatchers and risk review queues.
- Kafka event bus that receives ledger.entry.committed events emitted by LedgerV2.
- Kafka event bus providing topics for ledger entries, settlement batches, and refund approvals.
- Kafka event bus used to publish ledger entry committed events.
- Event bus experiencing consumer lag across all merchants during the incident.

## Knowledge Graph Relationships

### Outgoing
- **CALLS** -> [[RiskReviewQueue]] ([page](./riskreviewqueue.md)): Enqueues the refund payload into RiskReviewQueue (via EventBusKafka) for post-settlement processing.

### Incoming
- [[PaymentGateway]] ([page](./paymentgateway.md)) **CALLS** -> `EventBusKafka`: PaymentGateway enqueues the refund payload into RiskReviewQueue (via EventBusKafka).
- [[WebhookDispatcher]] ([page](./webhookdispatcher.md)) **DEPENDS_ON** -> `EventBusKafka`: Registered endpoints receive asynchronous events consumed from EventBusKafka by WebhookDispatcher.; WebhookDispatcher consumes EventBusKafka events to notify merchants.; WebhookDispatcher subscribes to EventBusKafka topics to receive events.
- [[SettlementWorker]] ([page](./settlementworker.md)) **DEPENDS_ON** -> `EventBusKafka`: SettlementWorker publishes settlement completion events to EventBusKafka.
- [[SettlementWorker]] ([page](./settlementworker.md)) **CALLS** -> `EventBusKafka`: SettlementWorker consumes committed entries during its 6-hour batch lock window from the event bus.
- [[LedgerV2]] ([page](./ledgerv2.md)) **CALLS** -> `EventBusKafka`: LedgerV2 emits ledger.entry.committed events to EventBusKafka.; LedgerV2 publishes ledger.entry.committed to EventBusKafka.
- [[INC-2026-02]] ([page](./inc_2026_02.md)) **AFFECTS** -> `EventBusKafka`: INC-2026-02 caused elevated EventBusKafka consumer lag across all merchants.

## Source Documents
- `apis/07_api_refund.md`
- `apis/08_api_merchant_webhooks.md`
- `architecture/01_system_overview.md`
- `architecture/03_ledger_v2_migration.md`
- `architecture/05_webhook_dispatcher.md`
- `incidents/14_adr_014_async_fraud.md`
- `incidents/16_incident_inc_2026_02.md`
