"""Apify Actor entrypoint for AI Search, llms.txt & MCP Readiness Auditor."""
from __future__ import annotations

import asyncio
from typing import Any, Dict, List

from src.auditor import audit_site

try:
    from apify import Actor
except ImportError:  # pragma: no cover
    Actor = None  # type: ignore


async def main() -> None:
    if Actor is None:
        raise RuntimeError("apify SDK not installed. Use src.auditor.audit_site directly.")
    async with Actor:
        actor_input: Dict[str, Any] = await Actor.get_input() or {}
        urls: List[str] = actor_input.get("urls") or ["https://anthropic.com", "https://stripe.com"]
        check_full = bool(actor_input.get("checkLlmsFull", True))
        check_mcp = bool(actor_input.get("checkMcpDiscovery", True))
        timeout_s = int(actor_input.get("timeoutSeconds", 10))
        timeout_s = max(3, min(25, timeout_s))

        Actor.log.info(f"Auditing {len(urls)} URL(s) for AI search, llms.txt & MCP readiness...")
        for raw_url in urls:
            res = audit_site(
                str(raw_url),
                check_llms_full=check_full,
                check_mcp_discovery=check_mcp,
                timeout=timeout_s,
            )
            await Actor.push_data(res)
            try:
                await Actor.charge(event_name="site-audited", count=1)
            except Exception as exc:
                Actor.log.warning(f"Charge skipped/not configured: {exc}")
            Actor.log.info(f"{res.get('url')} -> score={res.get('score')} ({res.get('grade')})")


if __name__ == "__main__":
    asyncio.run(main())
