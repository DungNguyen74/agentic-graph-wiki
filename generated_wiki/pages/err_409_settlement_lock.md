---
id: "err_409_settlement_lock"
name: "ERR-409-SETTLEMENT-LOCK"
type: "ERROR_INCIDENT"
aliases: []
sources: ["apis/07_api_refund.md", "incidents/14_adr_014_async_fraud.md"]
degree: 2
---

# ERR-409-SETTLEMENT-LOCK

> **Entity Type:** `ERROR_INCIDENT` | **Connections:** 1 outgoing, 1 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
`ERR-409-SETTLEMENT-LOCK` is an error code returned when a charge is locked inside a settlement batch window, representing a collision with [[SettlementWorker]] 6-hour batch locks. This error is caused by asynchronous reversals via [[POST /v2/refunds]] and also triggers when [[LedgerV2]] rejects immediate mutation.

## Document Notes
- Error code returned when a charge is locked inside a settlement batch window.
- Error code representing a collision with settlement worker 6-hour batch locks.

## Knowledge Graph Relationships

### Outgoing
- **CAUSED_BY** -> [[POST /v2/refunds]] ([page](./post_v2_refunds.md)): Asynchronous reversals via POST /v2/refunds could collide with SettlementWorker 6-hour batch locks (ERR-409-SETTLEMENT-LOCK).

### Incoming
- [[LedgerV2]] ([page](./ledgerv2.md)) **CAUSED_BY** -> `ERR-409-SETTLEMENT-LOCK`: LedgerV2 rejects immediate mutation with ERR-409-SETTLEMENT-LOCK.

## Source Documents
- `apis/07_api_refund.md`
- `incidents/14_adr_014_async_fraud.md`
