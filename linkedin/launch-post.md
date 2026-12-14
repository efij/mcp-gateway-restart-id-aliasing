<!-- DRAFT, not for publication. Rendered by the Research Engine, release r24-post-restart-id-aliasing v2, manifest sha256 d9fc862159daa5a13e93861c68ee763730e867d3c2e6e8f6aa560fa049e398c2. Owner approval and the agentgateway disclosure window come first. -->
# LinkedIn post

Post body starts below the line. Only `{{BLOG_URL}}` is left for the owner. Body length: 1041 characters (limit 1900). Every number in it cites a verified claim of the report.

---

I killed three MCP gateways mid tool call and read their own logs back. One kept no line for any call in flight at the kill, though the upstream server had run each one.

agentgateway writes its access line when a call ends. Under SIGKILL: 69 of 69, 72 of 72 and 14 of 14 in-flight calls had no line.

Its request ids restart at 1 with the process. At global debug, an id lookup of the killed call returned another session's line exactly where a rule computed from each draw predicted, in 30 of 30 draws. At info,request=debug it found no wrong line in 30 of 30.

Where the id lookup went wrong, session plus id or splitting at restart lines gave 0 wrong bindings. Docker MCP Gateway and ContextForge log before forwarding and had a line for every call.

I call the id half post-restart id aliasing; it extends CWE-694 and identifier reuse (arXiv 2610.35151). The project's docs now say these ids are unique only within one process. Reproduced offline, byte for byte.

Method, evidence and limits: {{BLOG_URL}}

#MCP #AgenticAI #DFIR #AppSec

---
