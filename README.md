# AI Search, llms.txt & MCP Readiness Auditor (GEO / AEO)

> **Quick Start ($0 to try):** Apify Free accounts include **$5/month free credit** (~500 free site audits at $0.01/site). Click **Start** with the prefilled demo URLs (`anthropic.com` & `stripe.com`) for instant GEO/AEO scores, or try the free browser auditor at https://eu-compliance-suite-api-w9d7.vercel.app/llms-audit.

**Fast, ultra-low-token technical auditor built for SEO/GEO agencies, SaaS teams, and AI Agents.**

Check whether ChatGPT (`GPTBot`, `OAI-SearchBot`), Claude (`ClaudeBot`, `anthropic-ai`), Perplexity (`PerplexityBot`), and MCP agents can actually discover, read, and cite your website.

## What It Audits (0–100 Score & Grade A–F)
1. **`/llms.txt` & `/llms-full.txt` (25 pts)** — Verifies HTTP 200, Markdown H1 structure, outbound links, estimated token budget (`len/4`), and **catches SPA HTML-fallback traps** (sites returning `<!doctype html>` on `/llms.txt`).
2. **AI-Bot `robots.txt` Access (25 pts)** — Audits 8 major crawlers (`GPTBot`, `OAI-SearchBot`, `ClaudeBot`, `anthropic-ai`, `PerplexityBot`, `Google-Extended`, `Applebot-Extended`, `CCBot`) as `ALLOWED`, `DISALLOWED`, or `UNSPECIFIED`.
3. **Structured Data & Citation Signals (20 pts)** — Parses `application/ld+json` schemas (`Organization`, `Product`, `FAQPage`, `Article`, `SoftwareApplication`), OpenGraph tags, canonical URL, and meta description.
4. **Static Crawler Readability (15 pts)** — Strips scripts/styles, counts visible words, and flags empty SPA shells (`<div id="root"></div>` with `<120` words).
5. **Agent & MCP Discovery (15 pts)** — Probes `/.well-known/mcp.json`, `/.well-known/ai-plugin.json`, `/mcp`, and `<link rel="alternate" type="text/markdown">`.

## Example Input
```json
{
  "urls": ["https://stripe.com", "https://docs.anthropic.com"],
  "checkLlmsFull": true,
  "checkMcpDiscovery": true,
  "timeoutSeconds": 10
}
```

## Built-In Safety
- Pure Python stdlib HTTP scanner (no heavy browser overhead, fast & cheap to run at scale).
- Strict SSRF guard blocks localhost, loopback, link-local, and private IP ranges.
- Zero external API keys required. MCP-ready low-token JSON output.

Built by **F Labs** · Free single-URL web checker: `https://eu-compliance-suite-api-w9d7.vercel.app/llms-audit`
