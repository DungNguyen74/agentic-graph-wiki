---
id: "riskreviewqueue"
name: "RiskReviewQueue"
type: "MODULE"
aliases: []
sources: ["apis/07_api_refund.md", "architecture/03_ledger_v2_migration.md", "policies/13_policy_data_retention.md"]
degree: 2
---

# RiskReviewQueue

> **Entity Type:** `MODULE` | **Connections:** 0 outgoing, 2 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
The `RiskReviewQueue` is a post-settlement processing module that handles high-value refund approvals and manages refunds when entries are locked under a [[SettlementWorker]] batch. It receives refund payloads enqueued via [[EventBusKafka]] and serves as the required routing mechanism for [[POST /v2/refunds]] when direct mutation is blocked.

## Document Notes
- Queue used for post-settlement processing and manual approvals.
- Queue that handles refunds when entries are under a SettlementWorker batch lock.
- Queue containing high-value refund approvals.

## Knowledge Graph Relationships

### Outgoing
- *(None)*

### Incoming
- [[EventBusKafka]] ([page](./eventbuskafka.md)) **CALLS** -> `RiskReviewQueue`: Enqueues the refund payload into RiskReviewQueue (via EventBusKafka) for post-settlement processing.
- [[POST /v2/refunds]] ([page](./post_v2_refunds.md)) **DEPENDS_ON** -> `RiskReviewQueue`: While a transaction is under a SettlementWorker batch lock, POST /v2/refunds cannot mutate the entry directly and must route the refund through RiskReviewQueue.

## Source Documents
- `apis/07_api_refund.md`
- `architecture/03_ledger_v2_migration.md`
- `policies/13_policy_data_retention.md`
