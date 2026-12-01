---
id: "post_v2_webhooks_register"
name: "POST /v2/webhooks/register"
type: "API"
aliases: []
sources: ["apis/08_api_merchant_webhooks.md", "apis/09_api_rate_limits.md", "architecture/04_auth_token_service.md", "architecture/05_webhook_dispatcher.md", "policies/10_policy_security_auth.md"]
degree: 3
---

# POST /v2/webhooks/register

> **Entity Type:** `API` | **Connections:** 2 outgoing, 1 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
The `POST /v2/webhooks/register` API v2 endpoint allows merchants to register HTTPS callback URLs and subscribed event types for the [[WebhookDispatcher]], subject to a quota of 10 requests per minute per merchant. It enforces [[POL-SEC-02]] requiring callback URLs to use TLS 1.2+ (blocking non-HTTPS URLs) and requires request authentication via [[AuthTokenService]], aligning with [[POL-SEC-01]] mandates for asymmetric RS256 JWT bearer tokens.

## Document Notes
- Allows merchants to register HTTPS callback URLs and subscribed event types for WebhookDispatcher.
- Webhook registration endpoint with a quota of 10 requests per minute per merchant.
- API v2 route requiring request authentication via AuthTokenService.
- API endpoint used by merchants to register webhook endpoints.
- API v2 endpoint for registering webhooks where non-HTTPS URLs are blocked.

## Knowledge Graph Relationships

### Outgoing
- **CALLS** -> [[WebhookDispatcher]] ([page](./webhookdispatcher.md)): POST /v2/webhooks/register allows merchants to register HTTPS callback URLs and subscribed event types for WebhookDispatcher.
- **ENFORCES** -> [[POL-SEC-02]] ([page](./pol_sec_02.md)): Enforces POL-SEC-02 requiring callback URLs to use TLS 1.2+.

### Incoming
- [[POL-SEC-01]] ([page](./pol_sec_01.md)) **ENFORCES** -> `POST /v2/webhooks/register`: POL-SEC-01 mandates that all NovaPay API v2 endpoints authenticate callers strictly via asymmetric RS256 JWT bearer tokens.

## Source Documents
- `apis/08_api_merchant_webhooks.md`
- `apis/09_api_rate_limits.md`
- `architecture/04_auth_token_service.md`
- `architecture/05_webhook_dispatcher.md`
- `policies/10_policy_security_auth.md`
