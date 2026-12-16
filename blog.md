---
title: "After an MCP gateway restart, a killed call's id can point to another session"
description: "A killed agentgateway call gets no access line; after the restart its id goes to a new request, so at global debug an id lookup returns another session's line."
slug: mcp-gateway-orphaned-call-id-rebinding
date: 2026-12-16
author: "Efi Jeremiah"
byline: "Efi Jeremiah / AgentDFIR Labs"
tags:
  - "MCP security"
  - "agentic AI"
  - "DFIR"
  - "audit logging"
  - "Lack of Audit and Telemetry"
  - "Insufficient Logging"
  - "security log management"
  - "Security Logging and Monitoring Failures"
  - "crash consistency"
  - "Use of Multiple Resources with Duplicate Identifier"
canonical: null
research_id: lead-20261208-when-three-open-source-mcp
report_id: r24-post-restart-id-aliasing
claims:
  - R24-C01@2
  - R24-C02@5
  - R24-C03@6
  - R24-C04@4
  - R24-C05@2
  - R24-C06@6
  - R24-C07@5
  - R24-C08@3
  - R24-C09@2
  - R24-C10@3
  - R24-C11@3
  - R24-C12@4
  - R24-C13@1
  - R24-C14@2
  - R24-C15@3
  - R24-C16@3
---

# After an MCP gateway restart, a killed call's id can point to another session

On agentgateway v1.8.1, a tool call killed in flight left no access line, and at global debug an id lookup of that call returned another session's line. Under SIGKILL agentgateway had no access line for 69 of 69, 72 of 72 and 14 of 14 in-flight calls that the stub server recorded, across three log configurations. agentgateway's request ids are per-process counters that start at 1. A reused id of a completed call finds two access lines, which an investigator sees; the killed call has no line of its own, so its reused id finds one line, the wrong one. At info,request=debug no line carried the killed call's id in any draw, so the lookup found no wrong line in 30 of 30 draws. At global debug, the lookup returned another session's line exactly where a rule computed from each draw predicted, in 30 of 30 draws, an outcome that is deterministic given the code, not a rate. Docker MCP Gateway and ContextForge at our LOG_LEVEL=INFO test setting write a start line before forwarding and had one for every in-flight call; ContextForge at its default level writes no per-call line at all.

> **Orphaned-call id rebinding:** An investigator who takes a killed call's id from its debug lines and looks it up in the access log finds exactly one line, and it belongs to another session: the gateway died before writing the call's own access line, and after the restart its counter gave the same id to a new request. It extends [the orphaned effect of arXiv 2611.23353](https://arxiv.org/abs/2611.23353) and [CWE-694](https://cwe.mitre.org/data/definitions/694.html).

## Key findings

- **We ran agentgateway v1.8.1, Docker MCP Gateway v0.44.3 and ContextForge v1.1.2, each pulled by pinned digest, in 18 cells; 190 of 190 confirmatory draws were valid and every cell reached its frozen n: 30 per primary cell, 5 per secondary cell.** Scope: Confirmatory batch, 18 cells, 3 gateways at pinned digests.
- **agentgateway v1.8.1 numbers `request.id` and `connection.id` with per-process counters that start at 1. Its access line, the `request` target, carries them only when that target is at DEBUG; the log formatter also adds both ids to any other event emitted inside the request's scope whenever that event's own level is enabled.** Scope: agentgateway v1.8.1 source at commit b22a72a0.
- **At `info,request=debug` after SIGKILL, no log line carried the killed call's id in any of 30 draws, so an id lookup returned no other session's line in 30 of 30 draws, for `request.id` and for `connection.id`. Given that absence, the zero follows from the join's definition; the absence itself was observed: at this level the ids reach only in-scope events whose own level is enabled, and none was emitted during a held call. Completed calls did share ids across the restart: in 30 of 30 draws, the post-restart access lines whose id also appears on a pre-crash access line matched the counter's prediction, the smaller of the completed pre-crash and post-restart call counts plus the two session-setup requests, 437 such lines in total.** Scope: agentgateway v1.8.1, info,request=debug, SIGKILL, 30 draws.
- **At global debug after SIGKILL, the set of killed calls whose id lookup returned exactly one access line, from another session, equalled the draw-only prediction in 30 of 30 draws, with 0 of 30 mismatched. We call such a lookup a wrong binding. The outcome is deterministic given the counter code and the harness-held calls, so it confirms the code path, not a rate.** Scope: agentgateway v1.8.1, global debug, SIGKILL, 30 draws.
- **At global debug, 31 killed calls were wrongly bound and 31 predicted, over 69 in-flight calls, in 15 of 30 draws; the `connection.id` wrong bindings equalled the `request.id` ones in 30 of 30 draws; the counts follow the experimenter's draw distribution and are not a rate.** Scope: agentgateway v1.8.1, global debug, SIGKILL, 30 draws, 69 in-flight calls.
- **At global debug, three checks were each available and each contradicted the id-only binding for 31 of 31 wrong bindings in docker logs: the session check, D1; duration arithmetic, D2; and the restart line, D3. All three hold by construction once their fields are logged. D1: a wrong binding is defined as one to a different session. D3: the bound line is a post-restart line, so a startup line lies between it and the killed call. D2: the bound line starts after the restart line whenever its duration is shorter than the time since the restart. What was measured is that the session header, the startup line and the line times and durations were in the sink.** Scope: 31 wrong bindings at global debug, docker logs sink.
- **At global debug, timestamp order alone, D4, was available for 31 of 31 wrong bindings and contradicted the binding for 0 of 31, by construction: the access line is written at completion, so a later timestamp fits a long call.** Scope: 31 wrong bindings at global debug, docker logs sink.
- **Under SIGKILL, agentgateway had no access line for 69 of 69 in-flight calls at global debug, 72 of 72 at `info,request=debug` and 14 of 14 at default `info`; every missing line was never written, with 0 written then dropped and 0 extra lines.** Scope: agentgateway v1.8.1 SIGKILL cells agw.debug.kill, agw.info.kill, agw.default.kill, 65 draws.
- **Under SIGTERM then restart, agentgateway wrote no access line for 25 of 25 held calls, 14 of 14 at `info,request=debug` and 11 of 11 at global debug, with 0 extra, inside the registered range of 0 to k per draw.** Scope: agentgateway v1.8.1 SIGTERM cells agw.info.term, agw.debug.term, 10 draws.
- **Under SIGKILL, Docker MCP Gateway and ContextForge at `LOG_LEVEL=INFO` had a start line for every in-flight call the stub recorded, with 0 missing and 0 extra lines; their completion lines were missing for 54 of 54 and 84 of 84 in-flight calls.** Scope: Docker MCP Gateway v0.44.3 and ContextForge v1.1.2 LOG_LEVEL=INFO, SIGKILL, 60 draws, 138 in-flight calls.
- **At its default `LOG_LEVEL`, ERROR, ContextForge v1.1.2 wrote no per-call line for any of 232 calls the stub recorded in 5 draws, crash or not: a configuration fact, reported apart from crash loss.** Scope: ContextForge v1.1.2 default LOG_LEVEL, SIGKILL, 5 draws.
- **Where id-only lookup gave a wrong binding at global debug, 40 bindings in 18 draws across the SIGKILL and SIGTERM cells, three other joins gave 0 wrong bindings: session plus id, id within one process lifetime with the log split at restart lines, and id plus a start time within 1 s of the killed call. The first two are 0 by construction: a join keyed on session cannot return another session's line, and the split cannot cross a restart. So these zeros confirm the joins' definitions on these logs, not a measured performance.** Scope: agentgateway v1.8.1 cells agw.debug.kill, 15 draws and 31 wrong bindings, and agw.debug.term, 3 draws and 9 wrong bindings.
- **agentgateway sent no request or connection id header upstream or in responses in 95 of 95 draws, and `/metrics` carried no id in the 95 scrapes; ContextForge sends a uuid `x-correlation-id` upstream and back.** Scope: agentgateway v1.8.1, 95 draws; ContextForge v1.1.2, 50 draws.
- **For 31 of 31 bindings at global debug the bound access line was the i-th post-restart request, where i is the in-flight id, 1.9 to 4.0 s after the restart line, median 2.5 s, at the harness request rate.** Scope: 31 wrong bindings at global debug.
- **Rerunning the same scoring code on the same committed input bundle, offline from a fresh clone with `make test` and `make report`, reproduced all 8 result files byte for byte against the committed hashes; the gateways were not rerun.** Scope: Offline rerun of make test and make report at commit f580bda.
- **At agentgateway website 8d21a74, read on 2026-12-10, the docs and the v1.8.1 repo Markdown did not mention the access-log `request.id`, and the default `info` level prints none; website commits 3160e47 and 5fb0070, dated 2026-12-10, now document `connection.id` and `request.id`, the count restarting at 1 when the proxy restarts, and uniqueness only within one proxy process.** Scope: agentgateway website 8d21a74, committed 2026-12-09, and repo Markdown at v1.8.1, read 2026-12-10; website 3160e47 and 5fb0070, read 2026-12-14.

## What did we test?

Three open-source MCP gateways pinned by digest, killed or stopped in the middle of tool calls against a stub server that records every call it executes, in 18 cells; 190 of 190 confirmatory draws were valid. The protocol, predictions and sample sizes were frozen after a pilot and before any confirmatory draw. Data is synthetic and nothing left an internal Docker network.

## Why can an id lookup point at the wrong session?

agentgateway writes the access line when a call ends, so a call killed in flight leaves none, and its request ids restart at 1 with the process. The id reuse alone is CWE-694, and the project's docs state it. Neither source states the interaction for logs; arXiv 2611.23811 describes it for protocol replies, where a client that reboots reuses a request id and takes a late reply to the old request for the new one. A completed pre-crash call whose id is reused finds two access lines, which an investigator sees. The killed call's id finds exactly one, because the orphaned effect removed its own line, and that line belongs to another session. We call this orphaned-call id rebinding; it extends the [orphaned effect of arXiv 2611.23353](https://arxiv.org/abs/2611.23353) and [CWE-694](https://cwe.mitre.org/data/definitions/694.html). It needs a log level that prints the killed call's id before it completes: global debug, not the default. At global debug, the bound line was the i-th post-restart request for 31 of 31 bindings, where i is the killed call's id. The 30 of 30 agreement with the draw-only rule is deterministic: it confirms the code path, not a rate. The harness built the in-flight calls by holding each one 8 s.

## What do agentgateway's docs say about these ids?

When we checked the docs for this study they did not mention the access-log request.id, and the default info level does not print it, so the claim was narrowed to the field itself. The same day, the project documented both ids, said the count restarts at 1 when the proxy restarts, and said each id is unique only within one proxy process. Our measurement is consistent with that text. MCPJam inspector PR #3633, merged 2026-08-02, had already given MCP RPC log event ids a per-process nonce so they never repeat across a restart. Id reuse across a restart and a fix were stated before this study, and arXiv 2611.23811 describes the crash case for protocol replies; this study measures it in MCP gateway logs, when a lookup binds the wrong session, and how well the session-plus-id join from arXiv 2612.04590 and a restart-aware join prevent it. At global debug, a whole-stream search for the id also returns the killed call's own debug events.

## Which checks catch the wrong binding?

At global debug under SIGKILL, the session header, duration arithmetic and the restart line each contradicted 31 of 31 wrong bindings. All three hold by construction once their fields are logged: a wrong binding is defined as one to another session; the bound line is a post-restart line, so a restart line lies between it and the killed call; and its start falls after the restart line whenever its duration is shorter than the time since the restart. What the 31 of 31 measured is that the session header, the restart line and the line times and durations were in the log, not how often the checks would work elsewhere. Timestamp order alone contradicted 0 of 31, also by construction: the bound line is a post-restart line, so a later time fits a long call. Where the id-only lookup went wrong at global debug, 40 times in 18 draws, joining on session plus id or splitting the log at restart lines gave 0 wrong bindings; both are 0 by construction, since neither join can return another session's line or cross a restart. At global debug under SIGKILL there were 31 wrong bindings over 69 in-flight calls, and 9 more under SIGTERM, 40 in all; that count follows our draw distribution and is not a rate.

## How do the three gateways differ on missing call lines?

This half replicates the orphaned effect of arXiv 2611.23353 on third-party gateways. agentgateway had no access line for any in-flight call under SIGKILL, nor for any held call under SIGTERM, 25 of 25. Docker MCP Gateway and ContextForge at our INFO test setting had a start line for every call and only their completion lines were missing. ContextForge at its default log level writes no per-call line at all, for any of 232 recorded calls in 5 draws.

## Can someone check the numbers?

We reran the same scoring code on the same committed input bundle, offline from a fresh clone, and got all 8 result files byte-identical; that checks the analysis, not the gateway runs. agentgateway sent no request or connection id upstream or in responses in 95 of 95 draws, so the upstream server's own records cannot be joined on it.

## What are the limits of this result?

- R24-C01: One host, one version per gateway.
- R24-C02: Read in the agentgateway v1.8.1 source at commit b22a72a0: counters in crates/core/src/telemetry.rs:45-46 and :73-77, formatter in telemetry.rs:386-395 and :620-626, access-line gate in crates/agentgateway/src/telemetry/log.rs:1945-1956. Our runs used default info, info,request=debug and global debug only, so no run isolates a non-request target at DEBUG; other versions not checked.
- R24-C03: Draws chosen by the experimenter; not a rate. One route and one upstream tool: another route, a policy or an upstream error could emit an in-scope info or warn event that carries the id.
- R24-C04: Global debug logs full headers and bodies; no prevalence claimed. Deterministic outcome: no interval is reported.
- R24-C05: Count set by the draw distribution; not a rate.
- R24-C06: Docker logs sink only; file sink not measured.
- R24-C07: Docker logs sink only.
- R24-C08: Process signal only; no host or power loss.
- R24-C09: Source fixes no order; count reported, not explained; pilot lost 8 of 12.
- R24-C10: The 54 and 84 missing completion lines are not counted as missing start lines. `LOG_LEVEL=INFO` is a test setting: ContextForge v1.1.2 docs disagree on the production level, INFO in securing.md:942 and ERROR in scale.md:1287; see docs/evidence/contextforge-v1.1.2-log-level.txt.
- R24-C11: Configuration fact, not crash loss. The settings default is ERROR in config_sections.py:91, but logging.md:47 and configuration.md:1114 list INFO as the default and the Helm chart sets INFO; which level operators run is not measured. See docs/evidence/contextforge-v1.1.2-log-level.txt.
- R24-C12: The session-plus-id and restart-split joins are zero by construction, see docs/adversarial-review.md AR-12; the start-time join depends on its 1 s window. The other 77 agentgateway draws had no id-only wrong binding, so their zeros say nothing.
- R24-C13: No trace sink configured for any gateway.
- R24-C14: Seconds reflect the harness request rate; longer uptime is derived, not measured.
- R24-C15: Same scoring code and input bundle; checks the analysis, not the gateway runs.
- R24-C16: The first documentation fact holds only at website 8d21a74; the change landed the same day as our first read. agentgateway schema/tracing.md on main at 718b211, dated 2026-12-04 and after v1.8.1, lists both ids without the restart note.
- One version per gateway, one host, synthetic traffic, experimenter-chosen draws; no prevalence. The agentgateway file sink was not measured. Global debug logs full request headers and bodies, so few deployments run it.

## FAQ

### Is this a vulnerability in agentgateway?

We report it as a logging hazard, not an attacker capability. We sent a private report to the agentgateway maintainers on 2026-12-14 and said we planned to publish on 2026-12-28. They closed it the same day as not a vulnerability, and we published on 2026-12-16.

### What should a gateway operator do?

Join on session plus id or split by restart line; neither can bind across sessions or restarts, and both gave 0 wrong bindings where the id-only lookup went wrong. Keep restart lines and timestamps in the log sink.

### Does this apply to my deployment?

We measured one version of each gateway on one host with synthetic traffic and give no prevalence. Inferred from source and not tested: several replicas writing to one log sink would repeat the same ids without any restart, because each process keeps its own counter.

### Is id reuse after a restart a new idea?

No. CWE-694 names it, an nginx user reported in 2015 that connection ids reset on restart, agentgateway's docs state that these ids are unique only within one proxy process, and MCPJam inspector PR #3633 already prevents restart reuse of MCP log event ids. The crash case is known as well: the Stephen paper, arXiv 2611.23811, describes a client that reuses a request id after a reboot and binds a late reply to the wrong request. This study measures that interaction in MCP gateway logs, the conditions under which it binds the wrong session, and how well the session-plus-id join from arXiv 2612.04590 and a restart-aware join prevent it.

### What is orphaned-call id rebinding?

Orphaned-call id rebinding is the crash-and-reuse wrong binding that arXiv 2611.23811 describes for protocol replies, found here in gateway access logs; it extends the orphaned effect of arXiv 2611.23353 and CWE-694. An investigator who takes a killed call's id from its debug lines and looks it up in the access log finds exactly one line, and it belongs to another session: the gateway died before writing the call's own access line, and after the restart its counter gave the same id to a new request. Plain id reuse would give two lines for that id, which an investigator notices; the orphaned effect removes the line that would have shown the duplicate.

By Efi Jeremiah / AgentDFIR Labs.

<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": [
        "ScholarlyArticle",
        "TechArticle"
      ],
      "headline": "After an MCP gateway restart, a killed call's id can point to another session",
      "description": "A killed agentgateway call gets no access line; after the restart its id goes to a new request, so at global debug an id lookup returns another session's line.",
      "datePublished": "2026-12-16",
      "dateModified": "2026-12-16",
      "url": "{{BLOG_URL}}",
      "author": {
        "@type": "Person",
        "name": "Efi Jeremiah",
        "url": "https://efijeremiah.com/",
        "sameAs": [
          "https://github.com/efij",
          "https://www.linkedin.com/in/efi-jeremiah/"
        ]
      },
      "keywords": "MCP security, agentic AI, DFIR, audit logging, Lack of Audit and Telemetry, Insufficient Logging, security log management, Security Logging and Monitoring Failures, crash consistency, Use of Multiple Resources with Duplicate Identifier, orphaned-call id rebinding",
      "about": [
        {
          "@type": "DefinedTerm",
          "name": "Lack of Audit and Telemetry"
        },
        {
          "@type": "DefinedTerm",
          "name": "Insufficient Logging"
        },
        {
          "@type": "DefinedTerm",
          "name": "security log management"
        },
        {
          "@type": "DefinedTerm",
          "name": "Security Logging and Monitoring Failures"
        },
        {
          "@type": "DefinedTerm",
          "name": "crash consistency"
        },
        {
          "@type": "DefinedTerm",
          "name": "Use of Multiple Resources with Duplicate Identifier"
        },
        {
          "@type": "DefinedTerm",
          "name": "orphaned-call id rebinding",
          "description": "An investigator who takes a killed call's id from its debug lines and looks it up in the access log finds exactly one line, and it belongs to another session: the gateway died before writing the call's own access line, and after the restart its counter gave the same id to a new request."
        }
      ]
    },
    {
      "@type": "FAQPage",
      "mainEntity": [
        {
          "@type": "Question",
          "name": "Is this a vulnerability in agentgateway?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "We report it as a logging hazard, not an attacker capability. We sent a private report to the agentgateway maintainers on 2026-12-14 and said we planned to publish on 2026-12-28. They closed it the same day as not a vulnerability, and we published on 2026-12-16."
          }
        },
        {
          "@type": "Question",
          "name": "What should a gateway operator do?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "Join on session plus id or split by restart line; neither can bind across sessions or restarts, and both gave 0 wrong bindings where the id-only lookup went wrong. Keep restart lines and timestamps in the log sink."
          }
        },
        {
          "@type": "Question",
          "name": "Does this apply to my deployment?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "We measured one version of each gateway on one host with synthetic traffic and give no prevalence. Inferred from source and not tested: several replicas writing to one log sink would repeat the same ids without any restart, because each process keeps its own counter."
          }
        },
        {
          "@type": "Question",
          "name": "Is id reuse after a restart a new idea?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "No. CWE-694 names it, an nginx user reported in 2015 that connection ids reset on restart, agentgateway's docs state that these ids are unique only within one proxy process, and MCPJam inspector PR #3633 already prevents restart reuse of MCP log event ids. The crash case is known as well: the Stephen paper, arXiv 2611.23811, describes a client that reuses a request id after a reboot and binds a late reply to the wrong request. This study measures that interaction in MCP gateway logs, the conditions under which it binds the wrong session, and how well the session-plus-id join from arXiv 2612.04590 and a restart-aware join prevent it."
          }
        },
        {
          "@type": "Question",
          "name": "What is orphaned-call id rebinding?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "Orphaned-call id rebinding is the crash-and-reuse wrong binding that arXiv 2611.23811 describes for protocol replies, found here in gateway access logs; it extends the orphaned effect of arXiv 2611.23353 and CWE-694. An investigator who takes a killed call's id from its debug lines and looks it up in the access log finds exactly one line, and it belongs to another session: the gateway died before writing the call's own access line, and after the restart its counter gave the same id to a new request. Plain id reuse would give two lines for that id, which an investigator notices; the orphaned effect removes the line that would have shown the duplicate."
          }
        }
      ]
    }
  ]
}
</script>
