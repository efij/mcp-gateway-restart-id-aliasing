---
title: "Request ids that restart with the process: MCP gateway logs after a crash"
description: "What happens to an MCP gateway's own call log when the gateway is killed mid-call, measured on agentgateway, Docker MCP Gateway and ContextForge."
slug: mcp-gateway-restart-id-aliasing
date: 2026-12-14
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
  - R24-C01@1
  - R24-C02@1
  - R24-C03@1
  - R24-C04@1
  - R24-C05@1
  - R24-C06@2
  - R24-C07@2
  - R24-C08@2
  - R24-C09@1
  - R24-C10@2
  - R24-C11@2
  - R24-C12@2
  - R24-C13@1
  - R24-C14@1
  - R24-C15@1
  - R24-C16@2
---

# Request ids that restart with the process: MCP gateway logs after a crash

On agentgateway v1.8.1, under the conditions below, both happened. Under SIGKILL it had no access line for 69 of 69, 72 of 72 and 14 of 14 in-flight calls that the stub server recorded, across three log configurations. Its request ids are per-process counters that start at 1. At info,request=debug, an id lookup of the killed call found no wrong line in 30 of 30 draws. At global debug, the lookup returned another session's line exactly where a rule computed from each draw predicted, in 30 of 30 draws. Docker MCP Gateway and ContextForge at our LOG_LEVEL=INFO test setting write a start line before forwarding and had one for every in-flight call; ContextForge at its default level writes no per-call line at all.

> **Post-restart id aliasing:** After a gateway restart, a lookup of the in-flight call's id over access lines returns exactly one access line, and it belongs to a different session. Builds on Use of Multiple Resources with Duplicate Identifier, Insufficient Logging. Nearest existing term: identifier reuse across restarts (arXiv 2610.35151; CWE-694). Extends: CWE-694 (https://cwe.mitre.org/data/definitions/694.html), identifier reuse (arXiv 2610.35151) (https://arxiv.org/abs/2610.35151).

## Key findings

- **We ran agentgateway v1.8.1, Docker MCP Gateway v0.44.3 and ContextForge v1.1.2, each pulled by pinned digest, in 18 cells; 190 of 190 confirmatory draws were valid and every cell reached its frozen n (30 per primary cell, 5 per secondary cell).** Scope: Confirmatory batch, 18 cells, 3 gateways at pinned digests.
- **agentgateway v1.8.1 numbers `request.id` and `connection.id` with per-process counters that start at 1 and prints them only when the `request` target is at DEBUG.** Scope: agentgateway v1.8.1 (commit b22a72a0) source, read in R1 and R2.
- **At `info,request=debug` after SIGKILL, J2 was 0 in 30 of 30 draws for `request.id` and for `connection.id`, and J1-access equalled min(N, M) + 2 in 30 of 30 draws (437 lines in total).** Scope: agentgateway v1.8.1, info,request=debug, SIGKILL, 30 draws.
- **At global debug after SIGKILL, the observed J2 ids equalled the draw-only prediction in 30 of 30 draws (mismatch 0 of 30, Wilson 95% upper bound 11.4%).** Scope: agentgateway v1.8.1, global debug, SIGKILL, 30 draws.
- **At global debug, 31 J2 ids were observed and 31 predicted over 69 in-flight calls, in 15 of 30 draws; `connection.id` J2 equalled `request.id` J2 in 30 of 30 draws; the counts follow the experimenter's draw distribution and are not a rate.** Scope: agentgateway v1.8.1, global debug, SIGKILL, 30 draws, 69 in-flight calls.
- **At global debug, the session check (D1), duration arithmetic (D2) and restart line (D3) were each available and each contradicted the id-only binding for 31 of 31 J2 bindings in docker logs.** Scope: 31 J2 bindings at global debug, docker logs sink.
- **At global debug, timestamp order alone (D4) was available for 31 of 31 J2 bindings and contradicted the binding for 0 of 31.** Scope: 31 J2 bindings at global debug, docker logs sink.
- **Under SIGKILL, agentgateway had no access line for 69 of 69 (global debug), 72 of 72 (`info,request=debug`) and 14 of 14 (default `info`) in-flight calls; every missing line was never written, with 0 written then dropped and 0 extra lines.** Scope: agentgateway v1.8.1 SIGKILL cells agw.debug.kill, agw.info.kill, agw.default.kill, 65 draws.
- **Under SIGTERM then restart, agentgateway wrote no access line for 25 of 25 held calls (14 of 14 at `info,request=debug`, 11 of 11 at global debug), extra 0, inside the registered range of 0 to k per draw.** Scope: agentgateway v1.8.1 SIGTERM cells agw.info.term, agw.debug.term, 10 draws.
- **Under SIGKILL, Docker MCP Gateway and ContextForge at `LOG_LEVEL=INFO` had a start line for every in-flight call the stub recorded (0 missing, 0 extra lines); their completion lines were missing for 54 of 54 and 84 of 84 in-flight calls.** Scope: Docker MCP Gateway v0.44.3 and ContextForge v1.1.2 LOG_LEVEL=INFO, SIGKILL, 60 draws, 138 in-flight calls.
- **At its default `LOG_LEVEL` (ERROR), ContextForge v1.1.2 wrote no per-call line for any of 232 calls the stub recorded in 5 draws, crash or not: a configuration fact, reported apart from crash loss.** Scope: ContextForge v1.1.2 default LOG_LEVEL, SIGKILL, 5 draws.
- **Where id-only lookup gave a wrong binding at global debug (40 bindings in 18 draws, SIGKILL and SIGTERM cells), J3, J4a and J4b gave 0 wrong bindings.** Scope: agentgateway v1.8.1 cells agw.debug.kill (15 draws, 31 J2 bindings) and agw.debug.term (3 draws, 9 J2 bindings).
- **agentgateway sent no request or connection id header upstream or in responses in 95 of 95 draws, and `/metrics` carried no id in the 95 scrapes; ContextForge sends a uuid `x-correlation-id` upstream and back.** Scope: agentgateway v1.8.1, 95 draws; ContextForge v1.1.2, 50 draws.
- **For 31 of 31 bindings at global debug the bound access line was the i-th post-restart request, where i is the in-flight id, 1.9 to 4.0 s after the restart line (median 2.5 s) at the harness request rate.** Scope: 31 J2 bindings at global debug.
- **A fresh agent working from a fresh clone reran `make test` and `make report` offline and got all 8 result files byte-identical to the committed hashes.** Scope: Offline rerun of make test and make report at commit f580bda.
- **At agentgateway website 8d21a74 (read at R1 on 2026-12-10) the docs and the v1.8.1 repo Markdown did not mention the access-log `request.id`, and the default `info` level prints none; website commits 3160e47 and 5fb0070, dated 2026-12-10, now document `connection.id` and `request.id`, the count restarting at 1 when the proxy restarts, and uniqueness only within one proxy process.** Scope: agentgateway website 8d21a74 (committed 2026-12-09) and repo Markdown at v1.8.1, read 2026-12-10; website 3160e47 and 5fb0070, read 2026-12-14.

## What did we test?

Three open-source MCP gateways pinned by digest, killed or stopped in the middle of tool calls against a stub server that records every call it executes, in 18 cells; 190 of 190 confirmatory draws were valid. The protocol, predictions and sample sizes were frozen after a pilot and before any confirmatory draw. Data is synthetic and nothing left an internal Docker network.

## Why can an id lookup point at the wrong session?

agentgateway writes the access line when a call ends, so a call killed in flight leaves none, and its request ids restart at 1 with the process. Once post-restart traffic reaches the killed call's id, a lookup of access lines by that id returns exactly one line from a different session. This is post-restart id aliasing; it extends CWE-694 (https://cwe.mitre.org/data/definitions/694.html) and identifier reuse in arXiv 2610.35151. At global debug, the bound line was the i-th post-restart request for 31 of 31 bindings, where i is the killed call's id. The 30 of 30 agreement with the draw-only rule is deterministic: it confirms the code path, not a rate. The harness built the in-flight calls by holding each one 8 s, and the wrong binding needs the non-default global debug level.

## What do agentgateway's docs say about these ids?

When we checked the docs for this study they did not mention the access-log request.id, and the default info level does not print it, so the claim was narrowed to the field itself. The same day, the project documented both ids, said the count restarts at 1 when the proxy restarts, and said each id is unique only within one proxy process. Our measurement is consistent with that text. MCPJam inspector PR #3633 (merged 2026-08-02) had already given MCP RPC log event ids a per-process nonce so they never repeat across a restart. The concept and a fix were stated before this study; what it adds is when a lookup binds the wrong session and which joins and checks catch it. At global debug, a whole-stream search for the id also returns the killed call's own debug events.

## Which checks catch the wrong binding?

At global debug under SIGKILL, the session header, duration arithmetic and the restart line each contradicted 31 of 31 wrong bindings, while timestamp order alone contradicted 0 of 31. Where the id-only lookup went wrong at global debug, 40 times in 18 draws, joining on session plus id or splitting the log at restart lines gave 0 wrong bindings. At global debug under SIGKILL there were 31 wrong bindings over 69 in-flight calls, and 9 more under SIGTERM (40 in all); that count follows our draw distribution and is not a rate.

## How do the three gateways differ on missing call lines?

This half replicates the orphaned effect of arXiv 2611.23353 on third-party gateways. agentgateway had no access line for any in-flight call under SIGKILL, nor for any held call under SIGTERM, 25 of 25. Docker MCP Gateway and ContextForge at our INFO test setting had a start line for every call and only their completion lines were missing. ContextForge at its default log level writes no per-call line at all, for any of 232 recorded calls in 5 draws.

## Can someone check the numbers?

A fresh agent with a fresh clone reran the analysis offline and got all 8 result files byte-identical. agentgateway sent no request or connection id upstream or in responses in 95 of 95 draws, so the upstream server's own records cannot be joined on it.

## What are the limits of this result?

- R24-C01: One host, one version per gateway.
- R24-C02: Source read through repo docs; not re-fetched at R9.
- R24-C03: Draws chosen by the experimenter; not a rate.
- R24-C04: Global debug logs full headers and bodies; no prevalence claimed.
- R24-C05: Count set by the draw distribution; not a rate.
- R24-C06: Docker logs sink only; file sink not measured. D1 contradicts a J2 binding by definition once available (J2 requires a different session), so its measured content is availability.
- R24-C07: Docker logs sink only.
- R24-C08: Process signal only; no host or power loss.
- R24-C09: Source fixes no order; count reported, not explained; pilot lost 8 of 12.
- R24-C10: Missing completion lines (54 and 84) are not counted as missing start lines. `LOG_LEVEL=INFO` is a test setting: ContextForge v1.1.2 docs disagree on the production level (securing.md:942 INFO, scale.md:1287 ERROR; docs/evidence/contextforge-v1.1.2-log-level.txt).
- R24-C11: Configuration fact, not crash loss. The settings default is ERROR (config_sections.py:91), but logging.md:47 and configuration.md:1114 list INFO as the default and the Helm chart sets INFO; which level operators run is not measured (docs/evidence/contextforge-v1.1.2-log-level.txt).
- R24-C12: J4a is zero by construction once a restart line exists (docs/adversarial-review.md AR-12); J3, J4a and J4b are source facts plus counts, not tests. The other 77 agentgateway draws had no id-only wrong binding, so their zeros say nothing.
- R24-C13: No trace sink configured for any gateway.
- R24-C14: Seconds reflect the harness request rate; longer uptime is derived, not measured.
- R24-C15: Same scoring code and input bundle; not an independent rerun of the gateways.
- R24-C16: The R1 documentation fact holds only at website 8d21a74; the change landed the same day as the R1 read. agentgateway schema/tracing.md on main (718b211, 2026-12-04, after v1.8.1) lists both ids without the restart note.
- One version per gateway, one host, synthetic traffic, experimenter-chosen draws; no prevalence. The agentgateway file sink was not measured. Global debug logs full request headers and bodies, so few deployments run it.

## FAQ

### Is this a vulnerability in agentgateway?

We report it as a logging hazard, not an attacker capability. A private report to the maintainers is drafted and has not been sent.

### What should a gateway operator do?

Join on session plus id or split by restart line; both gave 0 wrong bindings where the id-only lookup went wrong. Keep restart lines and timestamps in the log sink.

### Does this apply to my deployment?

We measured one version of each gateway on one host with synthetic traffic and give no prevalence. A multi-replica deployment repeats the same ids without any restart.

### Is post-restart id aliasing a new idea?

No. It extends CWE-694 and identifier reuse in arXiv 2610.35151; agentgateway's docs state the per-process id scope, and MCPJam inspector PR #3633 already prevents restart reuse of MCP log event ids. The study measures when the wrong binding happens and which joins prevent it.

### What is post-restart id aliasing?

post-restart id aliasing extends CWE-694 (https://cwe.mitre.org/data/definitions/694.html), identifier reuse (arXiv 2610.35151) (https://arxiv.org/abs/2610.35151). After a gateway restart, a lookup of the in-flight call's id over access lines returns exactly one access line, and it belongs to a different session. Unlike identifier reuse across restarts (arXiv 2610.35151; CWE-694), The parents state identifier reuse for host audit data (arXiv 2610.35151) and in general terms (CWE-694), and restart-at-1 reports concern a database and a mobile client; here the reuse is measured in MCP gateway access logs after a crash, where an access-line lookup of the in-flight call's id returns one line of another session, an outcome the orphaned-effect taxonomy of arXiv 2611.23353 does not cover..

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
      "headline": "Request ids that restart with the process: MCP gateway logs after a crash",
      "description": "What happens to an MCP gateway's own call log when the gateway is killed mid-call, measured on agentgateway, Docker MCP Gateway and ContextForge.",
      "datePublished": "2026-12-14",
      "dateModified": "2026-12-14",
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
      "keywords": "MCP security, agentic AI, DFIR, audit logging, Lack of Audit and Telemetry, Insufficient Logging, security log management, Security Logging and Monitoring Failures, crash consistency, Use of Multiple Resources with Duplicate Identifier, post-restart id aliasing",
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
          "name": "post-restart id aliasing",
          "description": "After a gateway restart, a lookup of the in-flight call's id over access lines returns exactly one access line, and it belongs to a different session."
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
            "text": "We report it as a logging hazard, not an attacker capability. A private report to the maintainers is drafted and has not been sent."
          }
        },
        {
          "@type": "Question",
          "name": "What should a gateway operator do?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "Join on session plus id or split by restart line; both gave 0 wrong bindings where the id-only lookup went wrong. Keep restart lines and timestamps in the log sink."
          }
        },
        {
          "@type": "Question",
          "name": "Does this apply to my deployment?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "We measured one version of each gateway on one host with synthetic traffic and give no prevalence. A multi-replica deployment repeats the same ids without any restart."
          }
        },
        {
          "@type": "Question",
          "name": "Is post-restart id aliasing a new idea?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "No. It extends CWE-694 and identifier reuse in arXiv 2610.35151; agentgateway's docs state the per-process id scope, and MCPJam inspector PR #3633 already prevents restart reuse of MCP log event ids. The study measures when the wrong binding happens and which joins prevent it."
          }
        },
        {
          "@type": "Question",
          "name": "What is post-restart id aliasing?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "post-restart id aliasing extends CWE-694 (https://cwe.mitre.org/data/definitions/694.html), identifier reuse (arXiv 2610.35151) (https://arxiv.org/abs/2610.35151). After a gateway restart, a lookup of the in-flight call's id over access lines returns exactly one access line, and it belongs to a different session. Unlike identifier reuse across restarts (arXiv 2610.35151; CWE-694), The parents state identifier reuse for host audit data (arXiv 2610.35151) and in general terms (CWE-694), and restart-at-1 reports concern a database and a mobile client; here the reuse is measured in MCP gateway access logs after a crash, where an access-line lookup of the in-flight call's id returns one line of another session, an outcome the orphaned-effect taxonomy of arXiv 2611.23353 does not cover.."
          }
        }
      ]
    }
  ]
}
</script>
