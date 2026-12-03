# Benchmark Report: Naive Vector RAG vs Agentic Graph-Wiki

| Question Group | Count | Naive RAG Correctness | Agentic Graph-Wiki Correctness | Naive RAG Non-Hallucination | Agentic Non-Hallucination | Avg Tokens (Base / Agent) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Single-Hop (1-hop) | 8 | 97.5% | **100.0%** | 100.0% | **100.0%** | 1062 / 3850 |
| Multi-Hop (2-3 hops) | 12 | 98.3% | **94.4%** | 100.0% | **100.0%** | 1245 / 7876 |
| Out-of-Scope | 5 | 100.0% | **100.0%** | 100.0% | **100.0%** | 1011 / 6061 |
| **Overall** | 25 | 98.4% | **97.3%** | 100.0% | **100.0%** | 1139 / 6225 |

## Per-Question Breakdown

| ID | Category | Naive RAG | Agentic Graph-Wiki | Agent Steps | Traversed Nodes |
| :--- | :--- | :---: | :---: | :---: | :--- |
| Q01 | single_hop | 1.00 | **1.00** | 1 | `sync_fraud_timeout_ms` |
| Q02 | single_hop | 0.80 | **1.00** | 1 | `pol_sec_01` |
| Q03 | single_hop | 1.00 | **1.00** | 1 | `-` |
| Q04 | single_hop | 1.00 | **1.00** | 1 | `pol_comp_03` |
| Q05 | single_hop | 1.00 | **1.00** | 1 | `-` |
| Q06 | single_hop | 1.00 | **1.00** | 1 | `pol_sec_02, webhookdispatcher, post_v2_webhooks_register` |
| Q07 | single_hop | 1.00 | **1.00** | 1 | `pol_sla_01` |
| Q08 | single_hop | 1.00 | **1.00** | 1 | `-` |
| Q09 | multi_hop | 0.80 | **1.00** | 1 | `adr_014, async_fraud_mode, pol_sla_01, pol_frd_02, paymentgateway...` |
| Q10 | multi_hop | 1.00 | **1.00** | 1 | `inc_2025_09, post_v2_charges, adr_015, legacyledger, enable_legacy_fallback...` |
| Q11 | multi_hop | 1.00 | **1.00** | 1 | `inc_2026_02, webhookdispatcher, eventbuskafka, circuitbreakerconfig, pol_sec_02...` |
| Q12 | multi_hop | 1.00 | **1.00** | 1 | `sessioncookiemiddleware, err_401_legacy_auth_blocked, pol_sec_01, authtokenservice, post_v2_charges...` |
| Q13 | multi_hop | 1.00 | **1.00** | 1 | `adr_014, settlementworker, ledgerv2, eventbuskafka, post_v2_refunds...` |
| Q14 | multi_hop | 1.00 | **1.00** | 1 | `idempotencystore, pol_comp_03, err_503_idem_unavailable, post_v2_charges, paymentgateway...` |
| Q15 | multi_hop | 1.00 | **0.50** | 2 | `legacyledger, inc_2025_09, paymentgateway, ledgerv2, adr_015...` |
| Q16 | multi_hop | 1.00 | **0.83** | 1 | `post_v2_charges, paymentgateway, idempotencystore, ratelimitermiddleware, fraudengine...` |
| Q17 | multi_hop | 1.00 | **1.00** | 1 | `webhookdispatcher` |
| Q18 | multi_hop | 1.00 | **1.00** | 1 | `eventbuskafka, riskreviewqueue, paymentgateway, ledgerv2, settlementworker...` |
| Q19 | multi_hop | 1.00 | **1.00** | 2 | `adr_014, async_fraud_mode, pol_sla_01, pol_frd_02, paymentgateway...` |
| Q20 | multi_hop | 1.00 | **1.00** | 1 | `idempotencystore, pol_comp_03, err_503_idem_unavailable, post_v2_charges, paymentgateway...` |
| Q21 | out_of_scope | 1.00 | **1.00** | 1 | `-` |
| Q22 | out_of_scope | 1.00 | **1.00** | 1 | `fraudengine` |
| Q23 | out_of_scope | 1.00 | **1.00** | 1 | `-` |
| Q24 | out_of_scope | 1.00 | **1.00** | 1 | `-` |
| Q25 | out_of_scope | 1.00 | **1.00** | 4 | `settlementworker, ledgerv2, eventbuskafka, post_v2_refunds, err_409_settlement_lock...` |
