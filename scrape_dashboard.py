"""
Uses the real Chrome browser (via Playwright) to load a FUZE dashboard
and extract all tracker IDs from the rendered page.
"""
import re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).parent
ENV_FILE = BASE_DIR / ".env"

def load_env(path):
    env = {}
    if not path.exists():
        return env
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        env[k.strip()] = v.strip()
    return env

def parse_cookies(raw_cookie: str) -> list[dict]:
    """Convert raw Cookie header string into Playwright cookie dicts."""
    cookies = []
    for part in raw_cookie.split(";"):
        part = part.strip()
        if not part or "=" not in part:
            continue
        name, _, value = part.partition("=")
        cookies.append({
            "name":   name.strip(),
            "value":  value.strip(),
            "domain": "fuze.verizon.com",
            "path":   "/",
        })
    return cookies

def scrape_dashboard(dashboard_url: str) -> list[str]:
    env = load_env(ENV_FILE)
    raw_cookie = env.get("FUZE_SESSION_COOKIE", "").strip()
    if not raw_cookie:
        print("ERROR: FUZE_SESSION_COOKIE not in .env")
        sys.exit(1)

    cookies = parse_cookies(raw_cookie)

    with sync_playwright() as p:
        # Use installed Chrome; ignore cert errors for Verizon SSL proxy
        browser = p.chromium.launch(
            channel="chrome",
            headless=True,
            args=["--ignore-certificate-errors"],
        )
        ctx = browser.new_context(ignore_https_errors=True)
        ctx.add_cookies(cookies)
        page = ctx.new_page()

        print(f"Loading dashboard: {dashboard_url}")
        try:
            page.goto(dashboard_url, wait_until="domcontentloaded", timeout=60000)
        except Exception as e:
            print(f"  Warning during goto: {e}")
        print(f"  Final URL: {page.url}")
        print(f"  Page title: {page.title()}")

        # Wait for JS to render content (dashboard says "Please give us a moment...")
        page.wait_for_timeout(15000)

        # Save screenshot after content loads
        page.screenshot(path="dashboard_screenshot.png", full_page=False)
        print("  Screenshot saved to dashboard_screenshot.png")

        # Get the full rendered HTML
        html = page.content()
        print(f"  Rendered HTML size: {len(html):,} chars")

        # Save HTML per dashboard (don't overwrite)
        import re as _re2
        _db_id = _re2.search(r'dashboard_id=(\d+)', dashboard_url)
        _db_id = _db_id.group(1) if _db_id else 'unknown'
        _html_path = BASE_DIR / f"dashboard_rendered_{_db_id}.html"
        _html_path.write_text(html, encoding="utf-8", errors="replace")
        print(f"  Saved rendered HTML to {_html_path.name}")

        # Extract tracker IDs from all links
        tracker_ids = set()

        # Method 1: spm_tracker_id in href/onclick/data attrs
        ids_in_html = re.findall(r'spm_tracker_id[="\'\s:]+(\d+)', html, re.IGNORECASE)
        tracker_ids.update(ids_in_html)

        # Method 2: Ask the page's JS to find all tracker links
        js_ids = page.evaluate("""() => {
            var ids = new Set();
            // All links
            document.querySelectorAll('a').forEach(a => {
                var m = (a.href || '').match(/spm_tracker_id=(\d+)/);
                if (m) ids.add(m[1]);
                var m2 = (a.getAttribute('onclick') || '').match(/spm_tracker_id=?['"=\s]*(\d+)/);
                if (m2) ids.add(m2[1]);
            });
            // data attributes
            document.querySelectorAll('[data-tracker-id],[data-spm-tracker-id],[data-tracker_id]').forEach(el => {
                var v = el.dataset.trackerId || el.dataset.spmTrackerId || el.dataset.tracker_id;
                if (v) ids.add(v);
            });
            // any element with spm_tracker_id in any attribute
            document.querySelectorAll('[href*="spm_tracker_id"],[src*="spm_tracker_id"],[onclick*="spm_tracker_id"]').forEach(el => {
                var text = el.outerHTML;
                var m = text.match(/spm_tracker_id=(\d+)/g) || [];
                m.forEach(x => ids.add(x.replace('spm_tracker_id=', '')));
            });
            return Array.from(ids);
        }""")
        tracker_ids.update(js_ids)

        # Method 3: scroll the page to trigger lazy-loaded content, then re-check
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(2000)
        js_ids2 = page.evaluate("""() => {
            var ids = new Set();
            document.querySelectorAll('a[href*=\"spm_tracker_id\"]').forEach(a => {
                var m = a.href.match(/spm_tracker_id=(\d+)/);
                if (m) ids.add(m[1]);
            });
            // Also scan all text content for 6-7 digit numbers near "tracker"
            var text = document.body.innerHTML;
            var matches = text.match(/spm_tracker_id[=&\"'\\s:]+(\d+)/g) || [];
            matches.forEach(x => {
                var m = x.match(/(\d+)/);
                if (m) ids.add(m[1]);
            });
            return Array.from(ids);
        }""")
        tracker_ids.update(js_ids2)

        # Extract (id, title) pairs from chart panels
        id_title_pairs = page.evaluate(r"""() => {
            var results = {};
            // Dashboard panels usually have a title element near the tracker link
            // Look for elements containing spm_tracker_id and walk up to find a title
            document.querySelectorAll('[href*="spm_tracker_id"],[onclick*="spm_tracker_id"]').forEach(el => {
                var m = (el.href || el.getAttribute('onclick') || '').match(/spm_tracker_id=(\d+)/);
                if (!m) return;
                var id = m[1];
                if (results[id]) return;
                // Walk up to find a panel/card title
                var node = el;
                for (var i = 0; i < 10; i++) {
                    node = node.parentElement;
                    if (!node) break;
                    // Look for header-like elements
                    var title = node.querySelector('h1,h2,h3,h4,.panel-title,.card-title,.widget-title,.k-window-title,.portlet-title-text,.box-title,.chart-title');
                    if (title && title.textContent.trim()) {
                        results[id] = title.textContent.trim();
                        return;
                    }
                }
                // Fallback: use the link's own text
                if (el.textContent.trim()) results[id] = el.textContent.trim();
            });
            return results;
        }""")

        browser.close()

    # Python-based title extraction is more reliable than JS DOM traversal
    # Pattern: title="CHART TITLE">... then nearby data-tracker-id="ID"
    py_titles = {}
    pattern = re.compile(
        r'title="([^"]{10,120})">[^<]{1,200}</span>.*?data-tracker-id="(\d+)"',
        re.DOTALL
    )
    for m in pattern.finditer(html):
        title = m.group(1).strip()
        tid = m.group(2)
        if any(x in title for x in ('LRD:', 'Expanded', 'http', 'fuze.verizon')):
            continue
        if tid not in py_titles:
            py_titles[tid] = title
    # Merge: py_titles fills gaps left by JS DOM traversal
    for tid, title in py_titles.items():
        if not id_title_pairs.get(tid):
            id_title_pairs[tid] = title

    return sorted(tracker_ids), id_title_pairs

if __name__ == "__main__":
    import json, re as _re
    url = sys.argv[1] if len(sys.argv) > 1 else (
        "https://fuze.verizon.com/tracker/app/jsp/dashboard/"
        "dashboard-details-page-v2.0.jsp?mode=view&dashboard_id=2444082"
    )
    # Extract dashboard_id for output filename
    db_id = _re.search(r'dashboard_id=(\d+)', url)
    db_id = db_id.group(1) if db_id else 'unknown'

    ids, titles = scrape_dashboard(url)
    print(f"\nFound {len(ids)} tracker IDs:")
    for tid in ids:
        name = titles.get(tid, "(no title found)")
        print(f"  {tid}  ->  {name}")

    # Save JSON results for downstream processing
    out = BASE_DIR / f"scraped_{db_id}.json"
    out.write_text(json.dumps({"dashboard_id": db_id, "url": url, "trackers": {t: titles.get(t, "") for t in ids}}, indent=2), encoding="utf-8")
    print(f"\nSaved to {out}")
