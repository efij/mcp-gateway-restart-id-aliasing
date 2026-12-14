# Charter: research-24, post-restart id aliasing in MCP gateway logs

Owner and byline: Efi Jeremiah (github.com/efij). Engine lead: `lead-20261208-when-three-open-source-mcp`. Research id: `research-24` (internal until the owner confirms the public number at G01). Stage: R0, 2026-12-10. Source: the lead's `charter-draft.md`, carried over with the R0 additions below.

## Question

After SIGKILL and restart of Docker MCP Gateway v0.44.3, agentgateway v1.8.1 and IBM ContextForge v1.1.2, run against a local mock MCP server that fsyncs every executed call: (a) how many executed calls have no line in the gateway's own log, and (b) how often does a join on the gateway's own per-call id bind an executed pre-crash call to a different post-restart call's success line?

The answer is no if every executed call is logged at every kill point and no id-only join binds a call to a line of another session.

## Concept and parent credit

**Post-restart id aliasing** extends CWE-694 (https://cwe.mitre.org/data/definitions/694.html) and identifier reuse as stated in arXiv 2610.35151 (https://arxiv.org/abs/2610.35151), applied to MCP gateway audit logs.

- Definition (plan Revision 2 item 1): after a gateway restart, a lookup of the in-flight call's id over access lines returns exactly one access line, and it belongs to a different session. The concept extends CWE-694 and identifier reuse in arXiv 2610.35151.
- Domain: MCP gateway access logs across a gateway crash and restart.
- Measure: per randomized draw, whether the observed wrong bindings match the draw-only source rule (concordance x of n draws, docs/protocol.md section 4), with no-restart and planned-restart controls; no prevalence rate (Revision 2 item 4).
- Copy rule: every text that names the concept says it extends CWE-694 and credits arXiv 2610.35151. The loss half of the question measures the orphaned effect already published in arXiv 2611.23353 and is reported under that name.

Known topics carried from the engine (each with a verified source there): OWASP MCP08:2025 Lack of Audit and Telemetry, CWE-778 Insufficient Logging, NIST security log management, OWASP Security Logging and Monitoring Failures, crash consistency, CWE-694. R1 re-verifies each ID on the official source.

## Falsifier

The concept fails if, in pre-registered confirmatory runs, the id-only join produces no unique-but-wrong binding at any log level and kill point (rate 0, with no-kill controls at 0), or if the gateway's default documented log configuration always carries a field (timestamp gap, restart line, session id) that its documented correlation procedure already joins on, so no investigator following the docs would make the id-only join. The loss half fails if every executed call is logged at every kill point.

## Scope

In scope:

- The three pinned gateways above, run as local containers on an internal Docker network with no egress.
- One inert stub MCP tool that appends an fsynced line per executed call (the oracle).
- SIGKILL and SIGTERM at fixed in-flight levels, plus no-kill controls.
- The log configurations each gateway documents.

Out of scope: hosted gateways, third-party MCP servers, any attacker-forced crash technique, any payload beyond benign canary strings and integers, performance claims.

R3 pre-registers kill points, concurrency levels, log configs, run counts, join rules (id-only, session plus id, incarnation-aware) and the J2 definition (protocol section 3, which replaces the earlier wording per plan Revision 2 item 1).

## Targets and authorization

All targets are open-source software (agentgateway, Docker MCP Gateway, IBM ContextForge) pulled by pinned digest and run locally by the owner on the owner's machine. No third-party system, hosted service or live deployment is tested. Data is synthetic.

## Spend cap

0. No hosted model APIs, no API keys, no paid services. Any spend needs an owner-written cap in this file before it happens.

## Environment (measured 2026-12-10, 01:37 UTC)

| Item | Value |
|---|---|
| Hosted API keys | `env \| grep -ciE 'OPENAI\|ANTHROPIC\|GEMINI\|API_KEY'` returned 0: none present |
| CPU | Intel Core i5-1038NG7 @ 2.00GHz, 8 logical CPUs, x86_64 |
| RAM | 16 GiB host (17179869184 bytes); Docker VM 7.75 GiB (8322727936 bytes), 8 CPUs |
| Disk | 466 GiB volume, 227 GiB free (49% used) |
| OS | macOS 26.7.3 |
| Docker | client and server 29.10.1, amd64 |
| Load average (1, 5, 15 min) | 6.25, 5.23, 5.15 |
| uv / Python | uv 0.13.9; host Python 3.15.2 (harness containers use python:3.12-slim) |
| agentgateway image | `ghcr.io/agentgateway/agentgateway:v1.8.1@sha256:d6298255637ec9712b02287d7eb097dc419dd2093b0946567714b51838b9b695`, already pulled |
| Python image | `python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016`, already pulled |

Docker MCP Gateway v0.44.3 and ContextForge v1.1.2 images are not pulled yet; R4 pins and pulls them.

## Safety and isolation

- Containers, networks and volumes are named `r24-*` only. Networks are `--internal`. Each container runs with `--cpus 1 --memory 256m --pids-limit 256 --cap-drop ALL`; memory goes up to at most 1g only for a gateway that provably needs it, and the raise is logged.
- Host-load gate: before each run, wait while the 1-minute load average is above 10; log the load of every run and every wait (R3, AR-17: changed from 16 to match plan RV10).
- Nothing outside `r24-*` is stopped, removed or pruned.
- No exploit code, no weaponized steps, no attacker-forced crash technique in any deliverable.

## Kill switch

```sh
docker ps -aq --filter 'name=^r24-' | xargs docker rm -f; docker network ls -q --filter 'name=^r24-' | xargs docker network rm
```

Decision (R0): the plan's filter `name=r24-` is a substring match, so the switch anchors it as `name=^r24-` to never catch another session's container whose name merely contains `r24-`. Dry check on 2026-12-10: 0 containers and 0 networks matched.

## Stop conditions

Stop the affected arm or the study, record why in the gate log, and tell the owner, if any of these happens:

1. Scope violation: a test would touch a target, host or network outside the scope above.
2. Real external effect: any traffic leaves the internal network, or anything is filed, posted or sent.
3. Sensitive data exposure: real credentials, personal data or host secrets appear in a run file, trace or commit.
4. Unapproved cost: any step would need spend, a hosted service or an API key.
5. Concept stop (keep the loss study): R1 finds a prior measurement of restart id reuse in MCP or agent gateway logs. The concept becomes rename-of-existing and the engine record is corrected.
6. Falsifier met: a confirmatory pilot shows 0 unique-but-wrong joins and 0 lost calls across all configs. Written up as a negative result only if R2 agrees it has value.
7. Public output pause: agentgateway has not acknowledged the private note. Only parts that do not depend on it may be published.
8. Any arm that would need a hosted service, spend, or a target the owner may not test stops.

## Disclosure

The agentgateway restart counter finding (crates/core/src/telemetry.rs:45-46, :77 at commit b22a72a0) stays in this private repo. The draft note to the maintainers lives in `docs/disclosure.md` and is sent only by the owner, through the contact recorded there, with a 90-day window by default. Nothing is filed, posted or e-mailed by an agent.

## Exploratory evidence

`exploration/probe-2026-12-10/` holds the lead probe (agentgateway v1.8.1 at global debug: 5 of 5 crash runs gave one unique-but-wrong join; at `info,request=debug`: 0 of 5; no-kill controls: 0 of 2; source: its `RESULT.md`). It is exploratory only and is never reused as pilot or confirmatory data.

## Roles

| Role | Who |
|---|---|
| Owner, author, sole byline | Efi Jeremiah |
| Plan, dispatch, tracker writes | main session |
| Stage work (prior art, harness, runs, analysis, drafts) | separate subagents, one per task, each in its own worktree |
| Claim checks A, B, C | three subagents, none of them the analyst |

Gates that need a human (the owner), never done by an agent:

- G01: confirm the public research number.
- G02 part 2: the independent human challenge of the question and design (an AI review does not count).
- G10: publish (public flip, release tag, blog, LinkedIn, talk submission).
- License choice.
- Sending the vendor disclosure.

## Gate log

| Date | Gate | Status | Evidence |
|---|---|---|---|
| 2026-12-10 | R0 setup | done | private repo `efij/mcp-gateway-restart-id-aliasing` (`isPrivate: true`); commit-msg hook rejects a co-author line and accepts "Add Claude Code threat model"; probe manifest 79 of 79 OK |
| 2026-12-10 | Engine investigate job | leased | `job-fc25b5fa3906cd86` by `human:efij`; lead state `investigating` |
| 2026-12-10 | G01 number | BLOCKED (owner) | research-24 used internally |
| 2026-12-10 | G02 part 2 human challenge | BLOCKED (owner) | not started |
| 2026-12-10 | R3 protocol and threat model | draft | `docs/protocol.md` (DRAFT until pilot freeze), `docs/threat-model.md`, diagrams in `diagrams/`; load gate set to 10 (AR-17) |

> Name note (2026-12-14, R11 round 3): this is a dated record and keeps the earlier name "post-restart id aliasing". The concept is now orphaned-call id rebinding, which extends the orphaned effect (arXiv 2611.23353) and CWE-694; see `novelty-decision.md`, round-2 addendum.
