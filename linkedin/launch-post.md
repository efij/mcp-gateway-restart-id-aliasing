# LinkedIn post

Post body starts below the line. Only `{{BLOG_URL}}` is left for the owner. Body length: 1710 characters (limit 1900). Every number in it cites a verified claim of the report.

---

I killed an MCP gateway in the middle of a tool call. After the restart, at global debug, looking up that call's id in the gateway's access log returned one line, and it belonged to a different session.

That gateway was agentgateway. It writes its access line when a call ends, so a killed call has none: under SIGKILL, 69 of 69, 72 of 72 and 14 of 14 in-flight calls had no line, though the upstream server ran each one.

Its request ids restart at 1 with the process. A reused id of a completed call finds two lines, which you would notice. The killed call has no line of its own, so at global debug its reused id found one line, another session's, exactly where a rule computed from each draw predicted, in 30 of 30 draws. That is deterministic: it confirms the code path on calls my harness held open, not a rate.

Session plus id, or splitting at restart lines, cannot bind across sessions or restarts by construction, and gave 0 wrong bindings where the id lookup went wrong. Docker MCP Gateway and ContextForge at LOG_LEVEL=INFO log before forwarding and had a start line for every in-flight call; at its default level ContextForge writes no per-call line at all.

I call the interaction orphaned-call id rebinding; it extends the orphaned effect of arXiv 2611.23353 and CWE-694. The id reuse is not mine: the project's docs say these ids are unique only within one process, MCPJam's inspector already adds a per-process nonce to MCP log ids, and arXiv 2611.23811 describes the crash case for protocol replies. The same scoring code, rerun on the same input bundle from a fresh clone, reproduces every result file byte for byte.

Method, evidence and limits: {{BLOG_URL}}

#MCP #AgenticAI #DFIR #AppSec

---
