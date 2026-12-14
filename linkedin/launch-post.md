# LinkedIn post

Post body starts below the line. Only `{{BLOG_URL}}` is left for the owner. Body length: 1407 characters (limit 1900). Every number in it cites a verified claim of the report.

---

I killed three MCP gateways mid tool call and read their own logs back. One kept no access line for any call in flight at the kill, though the upstream server had run each one.

agentgateway writes its access line when a call ends. Under SIGKILL: 69 of 69, 72 of 72 and 14 of 14 in-flight calls had no line.

Its request ids restart at 1 with the process. At global debug, an id lookup of the killed call returned another session's line exactly where a rule computed from each draw predicted, in 30 of 30 draws. That is deterministic: it confirms the code path on calls my harness held open, not a rate. At info,request=debug it found no wrong line in 30 of 30.

Where the id lookup went wrong, session plus id or splitting at restart lines gave 0 wrong bindings. Docker MCP Gateway and ContextForge at LOG_LEVEL=INFO log before forwarding and had a start line for every in-flight call; at its default level ContextForge writes no per-call line at all.

I call the id half post-restart id aliasing; it extends CWE-694 and identifier reuse (arXiv 2610.35151). The concept is not mine: the project's docs now say these ids are unique only within one process, and MCPJam's inspector already adds a per-process nonce to MCP log ids. What I add is when the wrong binding happens and which joins stop it. Reproduced offline, byte for byte.

Method, evidence and limits: {{BLOG_URL}}

#MCP #AgenticAI #DFIR #AppSec

---
