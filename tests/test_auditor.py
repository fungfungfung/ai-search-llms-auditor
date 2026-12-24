import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.auditor import audit_site, validate_public_url


def _mock_fetcher(mapping):
    def _fn(url: str, timeout: int = 10):
        return mapping.get(url, (404, "text/plain", "Not Found"))
    return _fn


class TestAiSearchAuditor(unittest.TestCase):
    def test_ssrf_blocks_localhost_and_private(self):
        self.assertFalse(validate_public_url("http://127.0.0.1/test", resolve_dns=False)[0])
        self.assertFalse(validate_public_url("http://169.254.169.254/latest", resolve_dns=False)[0])
        self.assertFalse(validate_public_url("http://localhost:8000", resolve_dns=False)[0])
        res = audit_site("http://127.0.0.1:8000")
        self.assertEqual(res["score"], 0)
        self.assertIn("Blocked", res.get("error", ""))

    def test_perfect_ai_ready_site_scores_90_plus(self):
        words = " ".join(["compliance"] * 220)
        home_html = (
            "<!doctype html><html><head><title>Acme AI</title>"
            '<meta name="description" content="Acme AI ready docs">'
            '<meta property="og:title" content="Acme AI">'
            '<meta property="og:description" content="Docs">'
            '<link rel="canonical" href="https://example.com/">'
            '<link rel="alternate" type="text/markdown" href="/llms.txt">'
            '<script type="application/ld+json">{"@type":"Organization","name":"Acme"}</script>'
            '<script type="application/ld+json">{"@type":"FAQPage","mainEntity":[]}</script>'
            f"</head><body><main><h1>Acme</h1><p>{words}</p></main></body></html>"
        )
        llms_txt = "# Acme AI\n> Official docs\n- [Guide](https://example.com/guide)\n- [API](https://example.com/api)\n"
        robots = "User-agent: *\nAllow: /\n"
        mcp = '{"name":"acme-mcp","version":"1.0"}'
        res = audit_site("https://example.com", fetch_fn=_mock_fetcher({
            "https://example.com": (200, "text/html", home_html),
            "https://example.com/llms.txt": (200, "text/plain", llms_txt),
            "https://example.com/llms-full.txt": (200, "text/plain", llms_txt * 4),
            "https://example.com/robots.txt": (200, "text/plain", robots),
            "https://example.com/.well-known/mcp.json": (200, "application/json", mcp),
        }))
        self.assertGreaterEqual(res["score"], 90, res)
        self.assertEqual(res["grade"], "A")
        self.assertEqual(res["llmsTxtStatus"], "OK")
        self.assertTrue(res["mcpReady"])

    def test_spa_html_fallback_and_blocked_ai_bots(self):
        spa_html = '<!doctype html><html><head><title>SPA</title></head><body><div id="root"></div></body></html>'
        robots = "User-agent: GPTBot\nDisallow: /\nUser-agent: ClaudeBot\nDisallow: /\n"
        res = audit_site("https://example.com", fetch_fn=_mock_fetcher({
            "https://example.com": (200, "text/html", spa_html),
            "https://example.com/llms.txt": (200, "text/html", spa_html),
            "https://example.com/llms-full.txt": (404, "text/html", spa_html),
            "https://example.com/robots.txt": (200, "text/plain", robots),
        }))
        self.assertEqual(res["llmsTxtStatus"], "HTML_FALLBACK_TRAP")
        self.assertGreaterEqual(res["aiBotsBlocked"], 2)
        self.assertTrue(res["isEmptySpaShell"])
        self.assertLess(res["score"], 35)


if __name__ == "__main__":
    unittest.main()
