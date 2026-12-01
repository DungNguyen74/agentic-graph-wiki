---
id: "enable_legacy_fallback"
name: "ENABLE_LEGACY_FALLBACK"
type: "CONFIG"
aliases: ["ENABLE_LEGACY_FALLBACK=true"]
sources: ["architecture/02_payment_gateway.md", "incidents/15_incident_inc_2025_09.md"]
degree: 2
---

# ENABLE_LEGACY_FALLBACK

> **Entity Type:** `CONFIG` | **Connections:** 1 outgoing, 1 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
`ENABLE_LEGACY_FALLBACK` is a legacy failover configuration flag previously used by [[PaymentGateway]] to route traffic to legacy infrastructure. Following [[INC-2025-09]] and ADR-015, this configuration flag is permanently set to false.

## Document Notes
- Configuration flag permanently set to false.
- Legacy failover configuration flag that routed traffic to legacy infrastructure.

## Knowledge Graph Relationships

### Outgoing
- **CAUSED_BY** -> [[INC-2025-09]] ([page](./inc_2025_09.md)): ENABLE_LEGACY_FALLBACK was permanently set to false after INC-2025-09 and ADR-015.

### Incoming
- [[PaymentGateway]] ([page](./paymentgateway.md)) **USES_CONFIG** -> `ENABLE_LEGACY_FALLBACK`: PaymentGateway triggered its legacy failover flag ENABLE_LEGACY_FALLBACK=true.

## Source Documents
- `architecture/02_payment_gateway.md`
- `incidents/15_incident_inc_2025_09.md`
