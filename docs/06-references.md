# 06. References

Every entry below comes from [prior-art.csv](prior-art.csv) (prior work, each ID opened and its title matched on the date in the last column) or from [standards-mapping.md](standards-mapping.md) (catalogue entries, re-verified on 2026-12-14). What each work does and the quote that bounds its overlap with this study are in those two files and in [related-work.md](related-work.md). Nothing here is cited from memory.

Orphaned-call id rebinding extends the orphaned effect of arXiv 2611.23353 and CWE-694 (https://cwe.mitre.org/data/definitions/694.html): a call killed before its completion-time access line leaves its reused id with exactly one access line after a restart, and that line belongs to another session. Id reuse across a restart alone is CWE-694 as agentgateway's docs state it (website 5fb0070), not a concept of this study. The loss half is a replication of the orphaned effect of arXiv 2611.23353.

## Parents of the two halves

| ID | Title | Role here |
|---|---|---|
| arXiv 2610.35151 | SoK: Timestamps Are Not a Time Model: Rethinking Temporal Reasoning in Host-Based Intrusion Detection (Heinzl, Nissl) | Identifier reuse prior art (parent of the earlier concept name, see `novelty-decision.md`): identifier reuse as an identity assumption under audit conclusions, stated for host audit data |
| CWE-694 | Use of Multiple Resources with Duplicate Identifier | Parent weakness of the rebinding half |
| arXiv 2611.23353 | Idempotency Is Not Recovery: A Fault-Injection Study of Language-Model Agent Tool Actions (Song Xu) | Parent of the loss half: the orphaned effect and the target-side oracle; this study replicates it on three gateways |
| CWE-778 | Insufficient Logging | Known topic for the loss half |

## Prior work and sources (from prior-art.csv)

| ID | Title | Authors | Date | URL | Verified |
|---|---|---|---|---|---|
| arXiv:2611.23353 | Idempotency Is Not Recovery: A Fault-Injection Study of Language-Model Agent Tool Actions | Song Xu | 2026-11-17 | https://arxiv.org/abs/2611.23353 | 2026-12-10 |
| arXiv:2610.35151 | SoK: Timestamps Are Not a Time Model: Rethinking Temporal Reasoning in Host-Based Intrusion Detection | Rene Heinzl; Markus Nissl | 2026-10-26 | https://arxiv.org/abs/2610.35151 | 2026-12-10 |
| CWE-694 | CWE-694: Use of Multiple Resources with Duplicate Identifier (5.0) | MITRE CWE | n/a | https://cwe.mitre.org/data/definitions/694.html | 2026-12-10 |
| CWE-778 | CWE-778: Insufficient Logging (5.0) | MITRE CWE | n/a | https://cwe.mitre.org/data/definitions/778.html | 2026-12-10 |
| arXiv:2611.40782 | No Decision Without a Record: Fail-Closed Evidence Completeness and Its Cost in an Agent Policy Decision Point | Animesh Shaw | 2026-11-30 | https://arxiv.org/abs/2611.40782 | 2026-12-10 |
| arXiv:2611.41784 | Estimating the agent actions that no log recorded: six conditions for capture-recapture over incomplete logs | Caio Theodoro | 2026-11-30 | https://arxiv.org/abs/2611.41784 | 2026-12-10 |
| arXiv:2609.35659 | Tracekit: Tamper-Evident Intent-Reasoning-Action Auditing for AI Agents | Bravish Ghosh | 2026-09-28 | https://arxiv.org/abs/2609.35659 | 2026-12-10 |
| arXiv:2609.38266 | Janus: Evidence-Before-Effect Sagas and Offline-Verifiable Provenance for Agentic LLMs | Mustafa Arslan | 2026-09-29 | https://arxiv.org/abs/2609.38266 | 2026-12-10 |
| arXiv:2608.17176 | The Acknowledgment Point Is the System: Durable Policy-Decision Receipts for AI Audit Evidence | Neeraj Kumar Singh Beshane | 2026-08-17 | https://arxiv.org/abs/2608.17176 | 2026-12-10 |
| arXiv:2610.35509 | Governing Enterprise AI Traffic at Scale: Design and Operation of a Policy-Driven, Multi-Vendor LLM Gateway on Envoy | Mithun Sasidharan; Srinivasan Manoharan; Rupesh Thakur; Abhinav TK; Ashwin Hegde; Anand Gautam | 2026-10-26 | https://arxiv.org/abs/2610.35509 | 2026-12-10 |
| arXiv:2612.04590 | Which Read Supplied That Reply? Auditing Shared and Cached MCP Work | Jie Pan; Weicheng Wang | 2026-12-02 | https://arxiv.org/abs/2612.04590 | 2026-12-10 |
| GH:MCPJam/inspector#3633 | fix: give RPC log events stable ids so replayed/re-ingested rows don't duplicate (merged at 1c88b8a3) | chelojimenez | 2026-08-02 | https://github.com/MCPJam/inspector/pull/3633 | 2026-12-14 |
| arXiv:2612.02531 | Forensic Answerability: When Do AI Agent Records Support a Claim? | Jinqian Zhang; Haojun Xia; Shujiang Wu; Chen Li; Jingkun Yue; Bibo Tu | 2026-12-01 | https://arxiv.org/abs/2612.02531 | 2026-12-10 |
| arXiv:2610.09581 | Correct Answers, Unsupported Findings: Evidence Binding in Forensic Reconstruction of LLM Agent Logs | Taehyeon Yun; Dongho Kim; Geonwoo Kim; Juyoung Seo; Minseok Hur; Moohong Min | 2026-10-07 | https://arxiv.org/abs/2610.09581 | 2026-12-10 |
| arXiv:2612.02513 | Forensic Visibility of Malicious Model Context Protocol (MCP) Servers: An Empirical Study Across Agent and Kernel Trust Boundaries | Cesar R. Beltrán-Hernández | 2026-11-30 | https://arxiv.org/abs/2612.02513 | 2026-12-10 |
| arXiv:2610.23449 | GatewayBench: Unified Capability and Security Evaluation Platform for MCP Gateways | Yitian Zheng; Zhaorun Chen; Haoyu Li; Bo Li | 2026-10-16 | https://arxiv.org/abs/2610.23449 | 2026-12-10 |
| arXiv:2611.31554 | Agent Recovery Gone Wrong: Measuring Harm Beyond Duplicate Calls | Artem Trofimov; Boris Novikov | 2026-11-23 | https://arxiv.org/abs/2611.31554 | 2026-12-10 |
| arXiv:2611.26665 | Testing Settlement Flags after Late Evidence and Process Restart | Zengjian Liu; Tommy He; ELE Zhao; HongLiang Sun | 2026-11-19 | https://arxiv.org/abs/2611.26665 | 2026-12-10 |
| arXiv:2611.41880 | Remote MCP Endpoints After the Stateless Revision: Compatibility and Protocol-Era Transitions | Ziyuan Wang; Genliang Zhu; Xiaobo Chen; Chu Wang | 2026-11-30 | https://arxiv.org/abs/2611.41880 | 2026-12-10 |
| arXiv:2612.00477 | Measuring Session State Recovery for Crashed LLM Agents | Sahil Suneja; Evaline Ju; Maia Iyer; Malgorzata Steinder; Fabio Oliveira | 2026-11-30 | https://arxiv.org/abs/2612.00477 | 2026-12-10 |
| GH:diennea/herddb#848 | Never reuse transaction ids across restarts and leader changes | diegosalvi | 2026-12-03 | https://github.com/diennea/herddb/pull/848 | 2026-12-10 |
| GH:react/react-native#60712 | [Android] Request ids restart at 1 in a new JS runtime, so an old download's events reach an unrelated new request ("Invalid response for blob") | isadovskiy-work | 2026-12-09 | https://github.com/react/react-native/issues/60712 | 2026-12-10 |
| GH:maximhq/bifrost#5348 | fix: prevent request ID collisions and preserve session log grouping | StrangeXin | 2026-07-18 | https://github.com/maximhq/bifrost/pull/5348 | 2026-12-10 |
| GH:maximhq/bifrost#9693 | [Bug]: Silent log loss when a client reuses `x-request-id` | cheriL | 2026-11-06 | https://github.com/maximhq/bifrost/issues/9693 | 2026-12-10 |
| GH:BerriAI/litellm#55084 | fix(spend-logs): give each row its own id when the client picks x-litellm-call-id | gulldan | 2026-11-29 | https://github.com/BerriAI/litellm/pull/55084 | 2026-12-10 |
| GH:vowstar/nocloom#69 | Keep transaction identities distinct across restart sessions | vowstar | 2026-12-01 | https://github.com/vowstar/nocloom/issues/69 | 2026-12-10 |
| GH:docker/mcp-gateway#591 | --log-calls: a refused call is logged as "Calling tool X"; refusals leave no line of their own | MattyIceMatrix | 2026-09-30 | https://github.com/docker/mcp-gateway/issues/591 | 2026-12-10 |
| systemd.journal-fields | systemd.journal-fields | systemd project | n/a | https://www.freedesktop.org/software/systemd/man/latest/systemd.journal-fields.html | 2026-12-10 |
| W3C:trace-context-2 | Trace Context Level 2 | W3C | n/a | https://www.w3.org/TR/trace-context-2/ | 2026-12-10 |
| OTel:trace-sdk | Tracing SDK \| OpenTelemetry | OpenTelemetry | n/a | https://opentelemetry.io/docs/specs/otel/trace/sdk/ | 2026-12-10 |
| RFC9293 | RFC 9293: Transmission Control Protocol (TCP) | W. Eddy (ed.) | 2022-08 | https://www.rfc-editor.org/rfc/rfc9293.html | 2026-12-10 |
| agentgateway-docs:access-logs-view | View and customize logs (agentgateway docs, latest = 1.8) | agentgateway project | n/a | https://agentgateway.dev/docs/standalone/latest/observability/access-logs/view/ | 2026-12-10 |
| agentgateway-docs:mcp-observability | MCP observability (agentgateway docs, latest = 1.8) | agentgateway project | n/a | https://agentgateway.dev/docs/standalone/latest/mcp/mcp-observability/ | 2026-12-10 |
| GH:agentgateway/website@5fb0070 | Trace attribute reference: `connection.id` and `request.id` restart at 1 and are unique only within one proxy process (commits 3160e47 and 5fb0070) | agentgateway project | 2026-12-10 | https://github.com/agentgateway/website/commit/5fb0070dacaa0f54f8ee116d2e0bc0d362c95886 | 2026-12-14 |
| GH:IBM/mcp-context-forge@v1.1.2-docs | ContextForge v1.1.2 docs on `LOG_LEVEL` (securing.md, scale.md, logging.md, charts/mcp-stack/values.yaml) | IBM | n/a | https://github.com/IBM/mcp-context-forge/tree/v1.1.2/docs/docs/manage | 2026-12-14 |
| agentgateway-src:v1.8.1 | agentgateway v1.8.1 source (crates/core/src/telemetry.rs, crates/agentgateway/src/telemetry/log.rs, crates/agentgateway/src/config.rs) | agentgateway project | 2026-12-01 | https://github.com/agentgateway/agentgateway/tree/b22a72a024a29699b559ea8df2deb32c7bcb4ccf | 2026-12-10 |

## Catalogue entries (from standards-mapping.md)

| ID | Name | Source | Version |
|---|---|---|---|
| CWE-694 | Use of Multiple Resources with Duplicate Identifier | https://cwe.mitre.org/data/definitions/694.html | CWE List 5.0 |
| CWE-778 | Insufficient Logging | https://cwe.mitre.org/data/definitions/778.html | CWE List 5.0 |
| MCP08:2025 | Lack of Audit and Telemetry (OWASP MCP Top 10) | https://owasp.org/www-project-mcp-top-10/ | 2025, repo commit `165fe0f` |
| AML.M0024 | AI Telemetry Logging and Monitoring (MITRE ATLAS mitigation, closest control only) | https://github.com/mitre-atlas/atlas-data | `v2026.11` |
| LLM06:2025 | Excessive Agency (OWASP Top 10 for LLM Applications; cited mitigation only, no risk ID mapped) | https://genai.owasp.org/llmrisk/llm062025-excessive-agency/ | 2025 |
| ASI02, ASI08 | Tool Misuse and Exploitation; Cascading Failures (OWASP Top 10 for Agentic Applications; cited mitigations only) | https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/ | 2026 |

Checked and not used, with reasons in [standards-mapping.md](standards-mapping.md): CWE-223, CWE-340, CWE-20, CWE-117, CWE-779, CWE-532, ATT&CK T1070, T1685, T1499, ATLAS AML.T0138. ATT&CK: no good fit for any row.
