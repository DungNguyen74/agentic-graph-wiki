---
id: "circuitbreakerconfig"
name: "CircuitBreakerConfig"
type: "CONFIG"
aliases: []
sources: ["apis/08_api_merchant_webhooks.md", "apis/09_api_rate_limits.md", "architecture/05_webhook_dispatcher.md", "incidents/16_incident_inc_2026_02.md"]
degree: 5
---

# CircuitBreakerConfig

> **Entity Type:** `CONFIG` | **Connections:** 1 outgoing, 4 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
`CircuitBreakerConfig` is a configuration deployed in [[WebhookDispatcher]] to isolate failing merchant queues and stop retry storms triggered by [[ERR-429-BURST]] (as seen in [[INC-2026-02]]). It defines exponential backoff, jitter, and per-merchant circuit breaker thresholds to prevent retry amplification loops.

## Document Notes
- Configuration that isolates failing merchant queues when rate limits or errors are hit.
- Configuration introduced to stop retry storms from WebhookDispatcher.
- Configuration defining exponential backoff and per-merchant circuit breaker thresholds.
- Configuration deployed in WebhookDispatcher adding exponential backoff, jitter, and per-merchant circuit breaking.

## Knowledge Graph Relationships

### Outgoing
- **MITIGATED_BY** -> [[ERR-429-BURST]] ([page](./err_429_burst.md)): Per-merchant circuit breaker prevents retry amplification loops triggered by ERR-429-BURST.

### Incoming
- [[WebhookDispatcher]] ([page](./webhookdispatcher.md)) **USES_CONFIG** -> `CircuitBreakerConfig`: CircuitBreakerConfig isolates the failing merchant queue when high volume hits ERR-429-BURST.; WebhookDispatcher was hardened with CircuitBreakerConfig following INC-2026-02.; INC-2026-02 was mitigated by deploying CircuitBreakerConfig in WebhookDispatcher.
- [[WebhookDispatcher]] ([page](./webhookdispatcher.md)) **MITIGATED_BY** -> `CircuitBreakerConfig`: WebhookDispatcher stormed retries until CircuitBreakerConfig was introduced.
- [[ERR-429-BURST]] ([page](./err_429_burst.md)) **AFFECTS** -> `CircuitBreakerConfig`: High volume hitting ERR-429-BURST causes CircuitBreakerConfig to isolate the failing merchant queue.
- [[INC-2026-02]] ([page](./inc_2026_02.md)) **MITIGATED_BY** -> `CircuitBreakerConfig`: INC-2026-02 was mitigated by deploying CircuitBreakerConfig.

## Source Documents
- `apis/08_api_merchant_webhooks.md`
- `apis/09_api_rate_limits.md`
- `architecture/05_webhook_dispatcher.md`
- `incidents/16_incident_inc_2026_02.md`
