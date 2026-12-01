---
id: "pol_comp_03"
name: "POL-COMP-03"
type: "POLICY"
aliases: ["Data Retention & Idempotency TTL"]
sources: ["apis/06_api_charge.md", "apis/07_api_refund.md", "incidents/15_incident_inc_2025_09.md", "policies/13_policy_data_retention.md"]
degree: 4
---

# POL-COMP-03

> **Entity Type:** `POLICY` | **Connections:** 2 outgoing, 2 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
POL-COMP-03 is a compliance policy that governs regulatory retention periods for financial records and operational caches across the NovaPay Core Platform, including a mandatory 24-hour TTL for idempotency records and audit entry retention for high-value refunds. [[PaymentGateway]] emits audit entries enforced by this policy to [[PostgresPrimary]], while [[IdempotencyStore]] enforces the 24-hour storage requirement governed by [[POL-COMP-03]].

## Document Notes
- Compliance policy requiring idempotency key storage for 24 hours.
- Compliance policy governing audit entry retention for high-value refunds.
- Policy mandating a 24-hour TTL for idempotency records.
- Governs regulatory retention periods for financial records and operational caches across NovaPay Core Platform.

## Knowledge Graph Relationships

### Outgoing
- **ENFORCES** -> [[PostgresPrimary]] ([page](./postgresprimary.md)): POL-COMP-03 governs regulatory retention periods for financial records in PostgresPrimary.
- **ENFORCES** -> [[IdempotencyStore]] ([page](./idempotencystore.md)): POL-COMP-03 governs operational caches and TTL rules for IdempotencyStore.

### Incoming
- [[IdempotencyStore]] ([page](./idempotencystore.md)) **ENFORCES** -> `POL-COMP-03`: Key stored in IdempotencyStore for 24 hours (POL-COMP-03).; IdempotencyStore records were evicted before the 24-hour TTL mandated by POL-COMP-03.
- [[PaymentGateway]] ([page](./paymentgateway.md)) **ENFORCES** -> `POL-COMP-03`: Emit an audit entry to PostgresPrimary retained under POL-COMP-03.

## Source Documents
- `apis/06_api_charge.md`
- `apis/07_api_refund.md`
- `incidents/15_incident_inc_2025_09.md`
- `policies/13_policy_data_retention.md`
