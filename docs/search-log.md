# Search log (R1 prior art, second pass)

Lead: `lead-20261208-when-three-open-source-mcp`. Research: research-24. Latest search date: 2026-12-10.

Engine rows store the raw response under `/Users/efij/projects/researches/.engine/evidence/sha256/`; the sha column is the `snapshot_sha256` the command printed. The engine arXiv index returns the 50 newest papers that match any term, so its rows are off-topic in every pass; alphaXiv carried the relevant hits. Hit counts are what the source reported. Only IDs a search returned are ranked in `prior-art.csv`; spec pages, CWE pages, vendor docs and source files were opened directly and are marked as such there.

## Pass 1: lead cycle 2 (2026-12-09 and 2026-12-10), ported

Source: `leads/lead-20261208-when-three-open-source-mcp/prior-art.md`, "Search ledger". Dates are 2026-MM-DD.

| # | Date | Query | Source | Hits | sha / note |
|---|---|---|---|---|---|
| 1 | 12-09 | MCP gateway audit log completeness crash | engine alphaxiv | 25 | 209abef27db2972ebd36277a0db7384679997854295aa9a179ee7c00636e725d |
| 2 | 12-09 | audit log loss under crash | engine alphaxiv | 25 | d4ddb8aa83a4ddf13946f5ade8da40b103ad878ea8ffdcfdbeb397b97a9db6cb (off-topic, vehicle crash) |
| 3 | 12-09 | crash consistency application logging | engine alphaxiv | 25 | d69a8d83a294f5db27ebe27f0e4310897dc6df2441ff141fd6c32019c2f82dcb (off-topic) |
| 4 | 12-09 | write-ahead logging audit trail tamper-evident agent | engine alphaxiv | 25 | 06cd23e356074d41456c8ab3a2c47b385d088af2e35896d7f3b6e132e8f71e8f |
| 5 | 12-09 | executed but unlogged tool calls | engine alphaxiv | 24 | 2e85175668fd2dd4923ef6f2b22cb0a73b3e2fd7924b7abd96094bd639486de4 |
| 6 | 12-09 | OpenTelemetry span loss process crash | engine alphaxiv | 25 | 3adb74c3f5c2909b9f6573b476a763aad0e1651c30ea542464cf9724f24b1f1c (off-topic) |
| 7 | 12-09 | agent tool call audit log durability | engine alphaxiv | 25 | 60c61f0d9351a950f5e655e04d0fb2d92fce7bf97297aeade44f6056c9b00e26 |
| 8 | 12-09 | fail-closed audit logging agent | engine alphaxiv | 23 | e2f857db44d74b5ec6cdbcfbcdde6646eb00ff68ab039b2642763806e07e905b |
| 9 | 12-09 | unlogged agent actions incomplete logs | engine alphaxiv | 24 | 690cf33764942394f0df741f9c385fee4aa42d4fc783b4a22dfc7138eb8c7934 |
| 10 | 12-09 | MCP gateway logging observability | engine alphaxiv | 25 | 89ae8bf24c58bc2ca91dd7c5cb6670630781958f9b5cd5ff193d47b7592ddb05 |
| 11 | 12-09 | log before execute ordering tool call record | engine alphaxiv | 24 | 747036c626b633366973ede64949f613c6d58bd8efb2d51d3b8d7fc5c78f77bf |
| 12 | 12-09 | process crash log record loss buffered | engine alphaxiv | 24 | 61bfb023941b83567ac738be2c1ad857862397ad17347b19dc2a99d2e3193fd8 |
| 13 | 12-09 | capture-recapture incomplete agent logs | engine alphaxiv | 21 | ca0f235a0b97ea25381e2d75341f41c319561a9a7941f0a7c248970a3fb25e1b |
| 14 | 12-10 | orphaned effect agent tool ledger | engine alphaxiv | 24 | 54a799f9fa312192d1260225c45d53db4bf7cde71a2c671920d418ccb2ac0f54 |
| 15 | 12-10 | acknowledgment point durable audit record | engine alphaxiv | 21 | cd6589e57373316f032f668ea8e2e0de80e1994d9676134f6d4de0bacd722368 |
| 16 | 12-10 | logged but not executed decisions executions | engine alphaxiv | 24 | e83c45b0be5f66b6b5a5b87b04b58e7fd11faebf64e21625aac139c09c31cf70 (off-topic) |
| 17 | 12-09 | crash consistency application logging | engine arxiv | 50 | 3a0e07d8567af67eced3765c72addce87ea1aff1d7c30eabb908fdfffe3428a5 (off-topic, recency) |
| 18 | 12-09 | executed but unlogged tool calls | engine arxiv | 50 | 06e4063d3cf8ec8557bdf9bc51713ec7d6011503a1a0286964a0593f0fc5a6a8 (off-topic) |
| 19 | 12-09 | fail-closed audit logging agent | engine arxiv | 50 | 600ead32c0a5558f28cb405642ee8ccda7bc61b8b48e0c27b615659b17cac03a (off-topic) |
| 20 | 12-09 | write-ahead logging audit trail tamper-evident agent | engine arxiv | 50 | 5552a9fea0d65787ac2e87333e1b2212416fc7f39aa558a397f9f269837f1288 (off-topic) |
| 21 | 12-10 | audit log crash | engine arxiv | 50 | 8217affe76beb530d6d77a42db90d87f074bec973a86f0592e39de609c5899c4 (off-topic) |
| 22 | 12-09 | 4 more arXiv queries (rows 1, 2, 6, 7 wording) | engine arxiv | 0 | HTTP 429 or read timeout; nothing stored |
| 23 | 12-10 | "executed but unlogged" OR "orphaned effect" audit log crash gateway | WebSearch | 18 links | neither phrase in use; OpenClaw audit docs and WorkOS blog opened |
| 24 | 12-10 | MCP gateway audit log lost on crash ... agentgateway ContextForge Docker | WebSearch | 20 links | vendor how-to pages; dev.to practitioner post opened |
| 25 | 12-10 | "log-calls" docker mcp gateway logging tool calls audit | WebSearch | 16 links | no Docker doc for the flag; read source instead |
| 26 | 12-10 | "executed-but-unlogged", "log commit point gateway", "orphaned effect" | `gh search code` | 0, 0, 4 unrelated game repos | no code uses the names for this idea |
| 27 | 12-10 | audit log / logs lost / flush logs / log-calls | `gh search issues` on the 3 repos | 27 unique | docker #557, #591; agentgateway #4256, #4605; ContextForge #217, #1857, #7063 |
| 28 | 12-10 | references [5] [6] [10] [11] [12] [19] [20] [21] [22] [23] [25] [26] [30] of 2611.40782 | read from its PDF | 13 | backward snowball; 5 opened below |

## Pass 2: lead cycle 3, concepts (2026-12-10), ported

Source: `leads/.../concepts-cycle3.md`, "Search ledger".

| Row | Tool | Query | Hits | sha | Cand; relevant hits |
|---|---|---|---|---|---|
| C1 | engine alphaxiv | audit loss window | 25 | e3b37cb42f20cf98e25d27eaff4a57e85db05136d0ce6a05a6a2a26709e26feb | a; off-topic |
| C2 | engine alphaxiv | window of vulnerability log durability process crash | 23 | b89339c1fdc5e7b6b311a878286c32633ed71aba0a9bd8d1256adc8f0f52ad22 | a; off-topic |
| C3 | engine alphaxiv | durability point write-ahead log acknowledgment crash | 25 | d0e6dc5cdeabdae4408e269360ae4d179028e711cbdb3dadc00b7b2e1563fe42 | b; 2608.17176 |
| C4 | engine alphaxiv | MCP session id resumption crash audit | 25 | d21321b9a2f6b2c765abb5c5c545e8a45931b2de5939f1f700a164946c7969e0 | d; 2612.00477, 2612.04590 |
| C5 | engine alphaxiv | correlation id join log effect after crash | 25 | 34d7657dcc27f90ac11b709e70a15d73dd6dd692231b67a4f6a7dff998e7f581 | c; off-topic |
| C6 | engine alphaxiv | request id reuse after restart log ambiguity | 25 | 030aa1270410b63bbf893a3fe38c0876abef3d483074629a23c387f15097babe | c,d; 2611.26665 |
| C7 | engine alphaxiv | Model Context Protocol gateway crash fault injection | 25 | 86b8481f21434c31f38b0359e72d009aa3d3447ba1a97fb9b6f626b70f70fbe4 | a,b,d; 2611.23353 |
| C8 | engine alphaxiv | orphaned effect taxonomy agent fault injection | 25 | aa848f4b4a4c1c9dbd03b02932f0d4105751900a732d9457043995d9776c0a0f | d; 2611.23353 |
| C9 | engine arxiv | audit loss window | 50 | 8bf36b99204bec36a6fe57d8538dc3b74059f80c95c683bd027c1c50d0007c70 | a; off-topic (recency index) |
| C10 | engine arxiv | MCP gateway crash audit log | 50 | cc18b6bcaeec14654c63ac09f33a886851c1b52d7386e599f44cc2dcfbf411ac | a,b; off-topic |
| C11 | engine arxiv | log joinability correlation identifier crash | 50 | daec9b1483c9939ef4d4052fa135166946b645579e45e7d9debc5f131e0aeedd | c; off-topic |
| C12 | engine arxiv | Streamable HTTP resumability MCP session | 50 | caab5ceb433e7aa03a705c2521525bee4b843712b59035c88336f03435655938 | d; off-topic |
| C13 | engine alphaxiv | identifier reuse restart incarnation epoch log correlation | 25 | 8b2e4448dd89df249cfa89f7fc46aaa9c5abaa5cbe7f58c24b2c1f452448af81 | c,d; 2611.26665 |
| C14 | engine alphaxiv | trace context propagation MCP tool call audit join | 25 | 1efbf2e23ecd8afe887df415cbf97964d02b2c1816cd7bfb67412597a034a652 | c; 2612.04590, 2612.02513 |
| C15 | engine alphaxiv | crash consistency persistence point application protocol vulnerability | 25 | 973743dc17a89f730e75a2a19a5b87f3947b3150973c84ea44bdee437dd20363 | b; off-topic |
| C16 | engine alphaxiv | logged but not executed proxy crash before forward | 25 | decfe52b14fae20b5e4a918799676c2265fe7d636d09f2dd6d76e8f45fa4a557 | b; off-topic |
| C17 | engine alphaxiv | agent gateway observability fails open audit queue loss | 25 | cdd266c894066ca78f347ad65805f6361c5750782ea35f165dab1c4cd5bc6489 | a; 2611.40996 |
| C18 | engine alphaxiv | kill -9 acknowledged record lost audit agent | 20 | 549c75299a0aa9b77b60d96d8937baada33728cadf01c248286edc56ad5b436f | a,b; 2611.40782 |
| C19 | engine alphaxiv | forensic answerability evidence gap agent records | 23 | 88bf68ee05cc3cddba76ca4bffd35bd29261edd84022e12114688f9ec927473d | c; 2612.02531, 2610.09581, 2612.01400 |
| C20 | engine alphaxiv | MCP proxy session re-initialize after restart duplicate tool call | 25 | a178d888632305175f2c0c386b4fe5ecefdf7b7e7e50c1dda9aa7979c4ffe65e | d; 2611.41880, 2612.00477, 2611.27095 |
| C21 | engine alphaxiv | record linkage exact identifier audit log loss estimate | 21 | a6412afc0b9c4d9bb70afbda99e18e5ce7a0ef800f4d853566fc35cc9cd5961b | c; 2611.41784 |
| C22 | engine alphaxiv | tamper window provenance log secure storage | 25 | b7c76624d515ada3fa6205b69978594b3cc46d671d754bd0051b9ea315fecd8d | a; off-topic |
| C23 | engine alphaxiv | gateway restart request counter identifier collision logs | 25 | 20dc2118d8836515c6f6b29f387a386f01f84a2bad156d6c322a93bded464405 | c,d; 2611.41784, 2612.10023 |
| C24 | engine alphaxiv | stateless MCP revision request identifier | 25 | efc8e412e08e3d3ef89580fcf6b3d64cbeea8203661cd3dbc73145a21a712a20 | c,d; 2611.41880, 2612.04590 |
| C25 | engine arxiv | orphaned effect tool action crash | 50 | 768315ef84c8f63d41ca1dd3ec2d32b12fc6813bcf80fcec9246a581c241dd8e | d; off-topic |
| C26 | engine arxiv | tamper window provenance log | 50 | a721ae10f8b2bb383cab23366376330c47f59319dd7ac1f93a7ae846c3bdf73b | a; off-topic |
| W1 | WebSearch | "window of vulnerability" asynchronous log flush crash lost records | 10 links | n/a | A; PostgreSQL async commit "risk window" (opened, title "PostgreSQL: Documentation: 19: 28.4. Asynchronous Commit"); FairCom, IBM Informix buffered logging (not opened) |
| W2 | WebSearch | "audit loss window" OR "audit gap" crash log flush | 15 links | n/a | A; neither phrase in use as a term; WinSeal PDF opened, "tamper window" quoted above |
| W3 | WebSearch | MCP streamable HTTP "Mcp-Session-Id" "Last-Event-ID" resumability redelivery specification | 17 links | n/a | D; MCP spec 2025-11-25 and 2026-07-28 transports pages fetched with curl and grepped |
| W4 | WebSearch | OpenTelemetry semantic conventions MCP "mcp.session.id" "jsonrpc.request.id" | 19 links | n/a | C; OTel GenAI MCP conventions fetched (raw.githubusercontent.com/open-telemetry/semantic-conventions-genai/main/docs/gen-ai/mcp.md): `jsonrpc.request.id` Conditionally Required "When the client executes a request" (line 163), `mcp.session.id` Recommended (line 169), both Development stability |
| W5 | WebSearch | MCP 2026-07-28 stateless revision request id reuse logging correlation audit gateway | 20 links | n/a | C, D; vendor migration posts only; none discusses id reuse for audit joins |
| W6 | WebSearch | "record linkage" OR "joinability" audit log tool call effect request id ambiguous after restart | 15 links | n/a | C; practitioner posts on correlation ids (tianpan.co "The Audit Trail Mismatch", DeepInspect "OpenAI Tool Call ID Correlation", both opened, titles match); no measurement |
| W7 | WebSearch | RFC 793 "quiet time" sequence number reuse after crash | 17 links | n/a | D; RFC 9293 opened, quiet-time sentence quoted above |
| W8 | WebSearch | "All File Systems Are Not Created Equal" crash vulnerabilities application update protocols ALICE | 10 links | n/a | B; ADSL page opened, title matches |
| G1 | `gh api` | docker/mcp-gateway at v0.44.3: log_calls.go, helpers.go, log/log.go | 3 files | n/a | C; fact 1 above |
| G2 | `gh api` | agentgateway at v1.8.1: telemetry/log.rs (4396 lines), core/src/telemetry.rs | 2 files | n/a | C, D; fact 2 above |
| G3 | `gh api` + curl | IBM/mcp-context-forge at v1.1.2: services/tool_service.py (9010 lines) | 1 file | n/a | C; fact 3 above |
| P1 | curl arXiv abs and HTML | 2611.23353, 2611.40782, 2612.04590, 2611.41784 full text; abstracts of 2612.00477, 2611.26665, 2612.02531, 2611.41880, 2610.09581, 2612.02513, 2611.27095, 2612.01400, 2612.10023 | 13 | n/a | all; titles match the engine results |

## Pass 3: lead cycle 4, identifier reuse (2026-12-10), ported

Source: `leads/.../prior-art-cycle4.md`, "Search ledger".

| Row | Tool | Query | Hits | sha | Relevant hits |
|---|---|---|---|---|---|
| D1 | engine alphaxiv | audit misattribution identifier reuse log | 25 | df9be5e922fc3ddfff70a09ac7d733b2a9650b134c50938adaa306c4ae427093 | none on topic (2609.29050 is RL credit misattribution) |
| D2 | engine alphaxiv | boot id incarnation number log identifier uniqueness | 24 | ef319520d52f87dd93b14962e822c0507476143a77879cb47edd7366be9accf0 | none (secure boot, retrieval ids) |
| D3 | engine alphaxiv | trace id randomness collision distributed tracing | 25 | 1948423135ae2a21684181cefc2ce9d30923ce9a8d524c2582bb20d5af9eba99 | tracing systems papers, none on id uniqueness |
| D4 | engine alphaxiv | attribution error forensic log correlation wrong request | 25 | 25a7eed00cb772dba60615943fd77bea95af34003bd930acc974b33f7e985538 | 2612.02531, 2610.09581 (already in cycle 3) |
| D5 | engine alphaxiv | monotonic counter reset restart identifier collision | 25 | 939e30548f010991f7f63837376310237ca4cc839f7bbe623de9772a8ae19196 | 2611.18126 (counter rollback, TPM), 2611.26665 (cycle 3) |
| D6 | engine alphaxiv | provenance graph identifier reuse process restart | 25 | 2abab1ec5375a890a0a03ef438990a702f3cdb0873192a90d616c30d6d7f097b | none on id reuse |
| D7 | engine alphaxiv | PID reuse provenance audit attack attribution | 25 | a768bcc69222ae0f3d1f612c77839745ffd889643e9c26d4488e36547195e15d | **2610.35151** (SoK, identifier reuse) |
| D8 | engine alphaxiv | request identifier uniqueness log correlation agent gateway | 23 | c9dc8181b502087289776642fa321b8f2d4337bd80b6f1c00a82d7b69b9f3433 | 2611.41784 (cycle 2/3), 2610.35509 (cycle 2) |
| D9 | engine arxiv | identifier reuse after restart log misattribution | 50 | eb04aecede071e4e00d3f5c5b8a380ca59dce64185b642efce9f7ddb5b245709 | off-topic (recency index) |
| D10 | engine arxiv | process identifier reuse provenance | 50 | b32c85f8e184f73806b7fae966da41fd0db95157517604d2b1e91c23333a451d | off-topic (recency index) |
| W1 | curl | W3C Trace Context Level 2, OTel Tracing SDK and API specs | 3 pages | n/a | randomness and uniqueness rules quoted below |
| W2 | curl | CWE 330, 340, 341, 694, 1204, 1241, 1265 definition pages | 7 pages | n/a | CWE-694 fits; 340/341 are predictability, not uniqueness; 1265 is reentrancy (not relevant) |
| W3 | curl | nginx core module docs, Envoy header docs | 2 pages | n/a | both generate random request ids |
| W4 | curl | systemd.journal-fields man page | 1 page | n/a | `_BOOT_ID`, `_SYSTEMD_INVOCATION_ID` |
| G1 | `gh search issues` | agentgateway/agentgateway: "request id", "request.id", "request_id restart", "connection.id", "x-request-id" | 15, 4, 0, 3, 15 | n/a | no issue on request id reuse after restart; #2421 is JSON-RPC id handling, not log ids |
| G2 | `gh api search/issues` | "request id collision restart", "request ids reset restart", "x-request-id collision", "request id counter restart logs" (in:title,body) | 8 shown each | n/a | herddb #848, react-native #60712, bifrost #5348, nocloom #69 opened |
| G3 | `gh api` + shallow clone | agentgateway v1.8.1, docker/mcp-gateway v0.44.3 (7e0f342), IBM/mcp-context-forge v1.1.2 source | see tables | n/a | id generation facts below |
| P1 | curl arXiv abs/HTML | 2610.35151 (full text), 2611.18126, 2611.26665, 2611.23353 (full text) | 4 | n/a | titles match engine results |

## Pass 4: R1 second pass (this run, 2026-12-10)

### Engine searches

| Row | Date | Tool | Query | Hits | sha | Relevant hits |
|---|---|---|---|---|---|---|
| A1 | 2026-12-10 | engine alphaxiv | MCP gateway audit log crash | 25 | fac96416240247447c05bbc7c34ee5f2ae805ede82a244f2d9892ccbf5960506 | 2610.23449 (GatewayBench, capability benchmark of 7 MCP gateways, no logs); 2612.02513, 2612.04590 (already known); 2611.40820 (governance differential testing, one self-built system) |
| A2 | 2026-12-10 | engine alphaxiv | agent gateway request id restart log correlation | 25 | 0e20afed4cef5a8e43c2e1a391631285085b19b221c53a83d4bd689cc6f9cb2d | 2611.41784, 2610.35509 (already known); 2610.15991 (revocation outcome contract across agent-tool gateways, tests restart persistence of a monitor, not log ids); rest off-topic (optimizer restarts) |
| A3 | 2026-12-10 | engine alphaxiv | MCP proxy logging forensics | 25 | 487b18e3b3c09ed248e3ec61a8895a3d45890b37779235a8bc783b740dfc2056 | 2611.27095 (receipt proxy, already in cycle 3), 2506.00274 (MCP in DFIR, tooling); none on gateway log ids |
| A4 | 2026-12-10 | engine alphaxiv | LLM gateway audit trail integrity | 25 | 04982a2972ed5ae0e791d2411bc03b090ff7256e75355f009fe7976612cfe7fa | 2611.40996, 2610.35509 (already known); rest off-topic |
| A5 | 2026-12-10 | engine alphaxiv | request counter reset after restart log identifier duplicate | 24 | 7bccfb7f44c9d724630945bdef03119167edddbbb753e8853cd7f7283cd62fb9 | 2611.26665 (already known), 2611.31554 (operation identity in agent recovery); none on log counters |
| A6 | 2026-12-10 | engine arxiv | MCP gateway request id restart audit log | 50 | b2a9c54cba8db7e47db9321c50bcecab16bb3b21fcd25aa93233026201f7ca03 | off-topic (recency index, all 2612.13xxx) |

### GitHub issue and pull request search

`gh api -X GET search/issues -f q="repo:<repo> <query> in:title,body"`, 2026-12-10. Hits are `total_count`; GitHub full-text search ranks by recent activity, so older issues may be missed. The top five titles of every row were read.

| Row | Repo | Query | Hits | Relevant |
|---|---|---|---|---|
| G-a1 | agentgateway/agentgateway | request id restart | 22 | none (#4628 webhook retry, #3622 MCP session expiry) |
| G-a2 | agentgateway/agentgateway | request_id reset | 0 | n/a |
| G-a3 | agentgateway/agentgateway | request id duplicate log | 8 | none (#2373 and #2421 are duplicate JSON-RPC responses, not log ids) |
| G-a4 | agentgateway/agentgateway | access log restart | 10 | none (#3198/#3199 accessLog policy selection) |
| G-a5 | agentgateway/agentgateway | request.id counter | 1 | none (#3282 rate-limit descriptor) |
| G-a6 | agentgateway/agentgateway | request id reuse | 32 | none (#4512 log retention) |
| G-d1 | docker/mcp-gateway | request id restart | 4 | none |
| G-d2 | docker/mcp-gateway | request_id reset | 0 | n/a |
| G-d3 | docker/mcp-gateway | request id duplicate log | 1 | none |
| G-d4 | docker/mcp-gateway | access log restart | 7 | none |
| G-c1 | IBM/mcp-context-forge | request id restart | 86 | none in top 5 |
| G-c2 | IBM/mcp-context-forge | request_id reset | 6 | none |
| G-c3 | IBM/mcp-context-forge | request id duplicate log | 81 | none in top 5 (#7829 correlated error on affinity forward) |
| G-c4 | IBM/mcp-context-forge | access log restart | 69 | none in top 5 |
| G-k1 | kgateway-dev/kgateway | request id restart | 26 | none |
| G-k2 | kgateway-dev/kgateway | request_id reset | 1 | none |
| G-k3 | kgateway-dev/kgateway | request id duplicate log | 2 | none |
| G-k4 | kgateway-dev/kgateway | access log restart | 24 | none (#13680 Envoy access log flush interval, a buffering default, not ids) |
| G-e0 | envoyproxy/ai-gateway | (all four queries) | HTTP 422 | `gh repo view envoyproxy/ai-gateway` resolves to theagentrouter/agent-router; queries rerun there |
| G-e1 | theagentrouter/agent-router | request id restart | 11 | none |
| G-e2 | theagentrouter/agent-router | request_id reset | 0 | n/a |
| G-e3 | theagentrouter/agent-router | request id duplicate log | 9 | none |
| G-e4 | theagentrouter/agent-router | access log restart | 8 | none |
| G-l1 | BerriAI/litellm | request id restart | 1525 | none in top 5 |
| G-l2 | BerriAI/litellm | request_id reset | 118 | none in top 5 |
| G-l3 | BerriAI/litellm | request id duplicate log | 1502 | #55084 (client-picked call id as spend-log row key), #55713 (call id as end-to-end request id) |
| G-l4 | BerriAI/litellm | access log restart | 411 | none in top 5 |
| G-b1 | maximhq/bifrost | request id restart | 94 | none in top 5 |
| G-b2 | maximhq/bifrost | request_id reset | 3 | none |
| G-b3 | maximhq/bifrost | request id duplicate log | 322 | #9693 (silent log loss when a client reuses x-request-id), opened |
| G-b4 | maximhq/bifrost | access log restart | 52 | none in top 5 |

One kgateway query (G-k4) hit the search rate limit on its initial attempt and was rerun after the reset; the row shows the rerun.

### Documentation and source reads (investigator persona, RV4)

| Row | Date | Tool | Target | Result |
|---|---|---|---|---|
| D-1 | 2026-12-10 | git clone, depth 1 | github.com/agentgateway/website at main, commit 8d21a7455d1909d093bdb19ba91e8e5310e76b4b | `content/docs/standalone/latest` is the 1.8 docs (release-notes.md:14 "highlights of the agentgateway 1.8 release") |
| D-2 | 2026-12-10 | grep over `content/docs/standalone/latest` | `request\.id`, `connection\.id`, `request_id`, `x-request-id` | 0 hits for `request.id` or `connection.id` in latest; `x-request-id` only in CORS examples |
| D-3 | 2026-12-10 | grep, same tree | `correlat` | 2 hits: grafana.md:121 (metrics with traces), access-logs/view.md:260 (session field) |
| D-4 | 2026-12-10 | grep, same tree | `trace\.id`, `trace_id` | mcp-observability.md:82, access-logs/export.md:213-227, integrations/llm/observability/braintrust.md:134 |
| D-5 | 2026-12-10 | git clone, depth 1 | github.com/agentgateway/agentgateway tag v1.8.1, commit b22a72a024a29699b559ea8df2deb32c7bcb4ccf | grep of all `*.md` for `request.id`, `connection.id`, `correlat`, `trace.id`: 4 hits (mcp/README.md:88, examples/microsoft-intune/README.md:27 and :312, examples/llm-semantic-routing/response-cache/README.md:91) |
| D-6 | 2026-12-10 | curl | agentgateway.dev pages for view, mcp-observability, debug | titles "View and customize logs", "MCP observability", "Debug your setup"; quoted sentences present on the live pages |

### ID verification

| Row | Date | Tool | Target | Result |
|---|---|---|---|---|
| V-1 | 2026-12-10 | curl arxiv.org/abs | 17 arXiv IDs in `prior-art.csv` | all 17 resolve; `citation_title` matches the CSV title |
| V-2 | 2026-12-10 | curl arxiv.org/html | 2610.35151, 2611.23353, 2611.41784, 2611.40782 | every load-bearing quote in the CSV found in full text; "misattribut" absent from 2611.23353 |
| V-3 | 2026-12-10 | curl cwe.mitre.org | CWE-694, CWE-778 | titles "CWE-694: Use of Multiple Resources with Duplicate Identifier (5.0)", "CWE-778: Insufficient Logging (5.0)" |
| V-4 | 2026-12-10 | gh api | 7 GitHub issues and pull requests in `prior-art.csv` | all resolve; react-native #60712 now lives at github.com/react/react-native |
| V-5 | 2026-12-10 | curl | systemd.journal-fields, W3C Trace Context Level 2, OTel Tracing SDK, RFC 9293 | titles match; quotes for systemd, OTel and RFC 9293 found |

Dropped: none of the IDs carried into the CSV failed verification. Lead items not carried over because no pass-4 claim rests on them: 2611.18126, 2612.10023, 2612.01400, 2611.27095, 2611.40996, WinSeal PDF, PostgreSQL async commit page, ALICE, CrashMonkey, Jepsen, WorkOS and dev.to posts, nginx and Envoy header docs, CWE-340 and CWE-341 (all remain in the lead files).

## Pass 5: before writing (R9a, 2026-12-14)

Engine arXiv adapter (`engine search lead-20261208-when-three-open-source-mcp arxiv "<query>"`), each raw response stored by the engine under its snapshot sha256. The adapter sends a bare query, which the arXiv API reads as an OR over all fields sorted by submission date, so the three briefed queries returned the 50 most recent submissions; they were rerun with `all:` terms joined by AND. Every returned title was read; abstracts were read for the two that touch gateways or agent protocols.

| Row | Date | Query | Hits | Snapshot (sha256, 12) | Result |
|---|---|---|---|---|---|
| P5-1 | 2026-12-14 | MCP gateway request id restart | 50 (cap) | 9ab8b48d0f1f | 50 most recent submissions, unrelated except 2612.16953 (abstract read: a session protocol for agent reliability, no gateway logs or ids) |
| P5-2 | 2026-12-14 | identifier reuse audit log restart | 50 (cap) | cc2e70687e82 | 50 most recent submissions, none on identifier reuse or gateway logs |
| P5-3 | 2026-12-14 | orphaned effect agent gateway crash | 50 (cap) | 72e3cec8b4a7 | 50 most recent submissions, none on gateway crash or logs |
| P5-4 | 2026-12-14 | all:MCP AND all:gateway AND all:restart | 1 | 56be96f35cdb | 2610.15991 "Revocation Is Not Complete at Receipt" (abstract read: revocation outcome contract across agent-tool gateways with restart persistence of its own monitor; no gateway log ids, no counter reuse) |
| P5-5 | 2026-12-14 | all:identifier AND all:reuse AND all:audit AND all:log | 3 | b4e30c6733e6 | 2611.40591, 2611.18027, 2602.11295: titles off-domain (trajectory collection, e-commerce cache logs, decision maps) |
| P5-6 | 2026-12-14 | all:orphaned AND all:effect AND all:agent | 6 | 7d57002491eb | 2611.23353 (already the loss parent); others off-domain |
| P5-7 | 2026-12-14 | all:MCP AND all:gateway AND all:log | 3 | abfb8a6e7abc | 2612.06553, 2611.30624, 2610.02861: tool ranking, tool-call smuggling, defense architecture; none on restart or ids |

Result: nothing returned closes either gap. We found no prior work that measures restart-induced `request.id` reuse in MCP gateway access logs, or that kills one of the three gateways and counts executed calls missing from its own log, searched on 2026-12-14.

## Pass 6: G02 prior-art challenge (2026-12-14, owner-delegated, performed by agent)

One fresh independent adversarial challenger, general web search, covering what passes 1 to 5 had not: general HTTP proxies, DFIR practice and distributed-systems literature. Queries: request id counter reset after restart logs misattribution forensics duplicate request id; HAProxy unique-id-format counter restart duplicate unique id; nginx $connection counter resets on reload restart log correlation duplicate; request killed mid-flight no access log entry written on completion crash forensics; log forensics identifier reuse after crash restart wrong attribution; arXiv 2026 MCP gateway crash restart request.id reuse access log orphaned call; "request id" "restarts at 1" log correlation wrong request after restart; SANS DFIR web server log correlation id collision across restart; Kong correlation-id "uuid#counter" worker restart; site:arxiv.org request identifier reuse restart audit log crash in-flight; Envoy access log not written when killed x-request-id.

Result: arXiv 2611.23811 (Stephen) states the crash-and-reuse wrong binding for protocol replies; nginx 2015, Oracle Endeca, Apache mod_unique_id and Kong cover reuse or its remedy; Tomcat bug 58702 (search snippet only) covers the missing access line for aborted requests. New rows in `prior-art.csv`. Not covered: Traefik, USENIX/NDSS/S&P/CCS proceedings beyond web search, RPC and NFS duplicate-request-cache literature (likely older precedent for the reuse half). Decision in `novelty-decision.md`, G02 addendum.

