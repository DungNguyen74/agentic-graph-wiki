---
id: "pol_sec_02"
name: "POL-SEC-02"
type: "POLICY"
aliases: ["Mandatory Webhook Signature Verification"]
sources: ["apis/08_api_merchant_webhooks.md", "architecture/05_webhook_dispatcher.md", "policies/10_policy_security_auth.md"]
degree: 3
---

# POL-SEC-02

> **Entity Type:** `POLICY` | **Connections:** 1 outgoing, 2 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
POL-SEC-02 is a security policy enforcing that all callback URLs processed by [[POST /v2/webhooks/register]] must use TLS 1.2+ (HTTPS). Additionally, it mandates that [[WebhookDispatcher]] sign every outbound webhook payload using HMAC-SHA256 within the `X-NovaPay-Signature` header.

## Document Notes
- Security policy enforcing that callback URLs must use TLS 1.2+.
- Security policy enforcing HMAC-SHA256 signatures in the X-NovaPay-Signature header for outbound webhooks.
- Mandates HTTPS and HMAC-SHA256 signature verification in the X-NovaPay-Signature header for all outbound webhooks.

## Knowledge Graph Relationships

### Outgoing
- **ENFORCES** -> [[WebhookDispatcher]] ([page](./webhookdispatcher.md)): POL-SEC-02 mandates that every outbound callback sent by WebhookDispatcher must traverse HTTPS and include an HMAC-SHA256 signature.

### Incoming
- [[POST /v2/webhooks/register]] ([page](./post_v2_webhooks_register.md)) **ENFORCES** -> `POL-SEC-02`: Enforces POL-SEC-02 requiring callback URLs to use TLS 1.2+.
- [[WebhookDispatcher]] ([page](./webhookdispatcher.md)) **ENFORCES** -> `POL-SEC-02`: Every outbound webhook payload is signed with HMAC-SHA256 in the X-NovaPay-Signature header, enforcing POL-SEC-02.

## Source Documents
- `apis/08_api_merchant_webhooks.md`
- `architecture/05_webhook_dispatcher.md`
- `policies/10_policy_security_auth.md`
