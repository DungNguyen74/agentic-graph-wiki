---
id: "settlementworker"
name: "SettlementWorker"
type: "MODULE"
aliases: []
sources: ["apis/07_api_refund.md", "architecture/01_system_overview.md", "architecture/03_ledger_v2_migration.md", "incidents/14_adr_014_async_fraud.md"]
degree: 4
---

# SettlementWorker

> **Entity Type:** `MODULE` | **Connections:** 3 outgoing, 1 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
[[SettlementWorker]] is a batch settlement daemon that aggregates and consumes committed ledger entries from [[EventBusKafka]] during 6-hour batch settlement windows, subsequently publishing settlement completion events back to the event bus. When charge transactions are locked inside this 6-hour window, it affects [[LedgerV2]] by causing immediate mutations to be rejected, while asynchronous reversals via [[POST /v2/refunds]] may concurrently collide with these locks.

## Document Notes
- Handles 6-hour batch settlement windows.
- Batch settlement daemon that aggregates cleared ledger entries every 6 hours.
- Worker that consumes committed entries during its 6-hour batch lock window.
- Worker processing 6-hour batch settlement locks.

## Knowledge Graph Relationships

### Outgoing
- **AFFECTS** -> [[LedgerV2]] ([page](./ledgerv2.md)): When a charge transaction is currently locked inside a SettlementWorker 6-hour batch settlement window, LedgerV2 rejects immediate mutation.
- **DEPENDS_ON** -> [[EventBusKafka]] ([page](./eventbuskafka.md)): SettlementWorker publishes settlement completion events to EventBusKafka.
- **CALLS** -> [[EventBusKafka]] ([page](./eventbuskafka.md)): SettlementWorker consumes committed entries during its 6-hour batch lock window from the event bus.

### Incoming
- [[POST /v2/refunds]] ([page](./post_v2_refunds.md)) **AFFECTS** -> `SettlementWorker`: Asynchronous reversals via POST /v2/refunds could collide with SettlementWorker 6-hour batch locks.

## Source Documents
- `apis/07_api_refund.md`
- `architecture/01_system_overview.md`
- `architecture/03_ledger_v2_migration.md`
- `incidents/14_adr_014_async_fraud.md`
