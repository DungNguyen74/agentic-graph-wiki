---
id: "webhookdispatcher"
name: "WebhookDispatcher"
type: "MODULE"
aliases: []
sources: ["apis/08_api_merchant_webhooks.md", "apis/09_api_rate_limits.md", "architecture/01_system_overview.md", "architecture/05_webhook_dispatcher.md", "incidents/16_incident_inc_2026_02.md", "policies/10_policy_security_auth.md", "policies/13_policy_data_retention.md"]
degree: 9
---

# WebhookDispatcher

> **Entity Type:** `MODULE` | **Connections:** 6 outgoing, 3 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
WebhookDispatcher is an outbound delivery service that consumes asynchronous events from [[EventBusKafka]] to securely dispatch signed HTTPS POST callbacks to registered merchant endpoints, enforcing [[POL-SEC-02]]. Following traffic amplification and retry storms during [[INC-2026-02]], the module was hardened with [[CircuitBreakerConfig]] to isolate failing merchant queues upon encountering ERR-429-BURST, while failed deliveries are archived in [[PostgresPrimary]].

## Document Notes
- Consumes asynchronous events from EventBusKafka and dispatches webhooks to registered merchant endpoints.
- Dispatcher that stormed retries during INC-2026-02.
- Outbound delivery service consuming EventBusKafka events to notify merchants with signed HTTP callbacks.
- Subscribes to EventBusKafka topics and delivers signed HTTP POST callbacks to merchant endpoints.
- Component responsible for dispatching webhooks, which suffered backlogs and traffic amplification.
- Dispatcher responsible for sending outbound callbacks securely over HTTPS with signatures.
- Dispatches webhooks and generates failed delivery records.

## Knowledge Graph Relationships

### Outgoing
- **DEPENDS_ON** -> [[EventBusKafka]] ([page](./eventbuskafka.md)): Registered endpoints receive asynchronous events consumed from EventBusKafka by WebhookDispatcher.; WebhookDispatcher consumes EventBusKafka events to notify merchants.; WebhookDispatcher subscribes to EventBusKafka topics to receive events.
- **USES_CONFIG** -> [[CircuitBreakerConfig]] ([page](./circuitbreakerconfig.md)): CircuitBreakerConfig isolates the failing merchant queue when high volume hits ERR-429-BURST.; WebhookDispatcher was hardened with CircuitBreakerConfig following INC-2026-02.; INC-2026-02 was mitigated by deploying CircuitBreakerConfig in WebhookDispatcher.
- **MITIGATED_BY** -> [[CircuitBreakerConfig]] ([page](./circuitbreakerconfig.md)): WebhookDispatcher stormed retries until CircuitBreakerConfig was introduced.
- **CAUSED_BY** -> [[INC-2026-02]] ([page](./inc_2026_02.md)): During INC-2026-02, WebhookDispatcher stormed retries until CircuitBreakerConfig was introduced.; Following INC-2026-02 (Webhook Storm), WebhookDispatcher was hardened with CircuitBreakerConfig.
- **ENFORCES** -> [[POL-SEC-02]] ([page](./pol_sec_02.md)): Every outbound webhook payload is signed with HMAC-SHA256 in the X-NovaPay-Signature header, enforcing POL-SEC-02.
- **DEPENDS_ON** -> [[PostgresPrimary]] ([page](./postgresprimary.md)): Dead-lettered webhooks are archived in PostgresPrimary for 30 days for manual replay.; Failed deliveries from WebhookDispatcher are retained in PostgresPrimary.

### Incoming
- [[POST /v2/webhooks/register]] ([page](./post_v2_webhooks_register.md)) **CALLS** -> `WebhookDispatcher`: POST /v2/webhooks/register allows merchants to register HTTPS callback URLs and subscribed event types for WebhookDispatcher.
- [[INC-2026-02]] ([page](./inc_2026_02.md)) **AFFECTS** -> `WebhookDispatcher`: INC-2026-02 caused a 40-minute delivery backlog in WebhookDispatcher.
- [[POL-SEC-02]] ([page](./pol_sec_02.md)) **ENFORCES** -> `WebhookDispatcher`: POL-SEC-02 mandates that every outbound callback sent by WebhookDispatcher must traverse HTTPS and include an HMAC-SHA256 signature.

## Source Documents
- `apis/08_api_merchant_webhooks.md`
- `apis/09_api_rate_limits.md`
- `architecture/01_system_overview.md`
- `architecture/05_webhook_dispatcher.md`
- `incidents/16_incident_inc_2026_02.md`
- `policies/10_policy_security_auth.md`
- `policies/13_policy_data_retention.md`
