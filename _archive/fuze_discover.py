"""
FUZE Discovery -- downloads all tracker CSVs and reports which ones
have Kozora rows, what sites are in them, and what (A) columns exist.
Run this once to populate tracker_config.csv intelligently.
"""

import csv
import os
import re
import sys
import warnings
from datetime import datetime
from pathlib import Path

import requests

warnings.filterwarnings("ignore", message="Unverified HTTPS request")

BASE_DIR     = Path(__file__).parent
ENV_FILE     = BASE_DIR / ".env"
TODAY_STR    = datetime.now().strftime("%Y-%m-%d")
DOWNLOAD_DIR = BASE_DIR / "downloads" / TODAY_STR
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
REPORT_FILE  = BASE_DIR / f"discovery_{TODAY_STR}.txt"

MY_NAME = "Kozora"

TRACKER_IDS = [
    "3603993","3604871","3604872","3603996","3604873","3603998","3604001",
    "3604883","3606734","3604884","3604885","3605242","2774343","3607759",
    "3604886","3604887","3607769","3607770","3604962","3607773","3607775",
    "3604966","3604968","3604972","3604973","3604974","3607876","3605052",
    "3607878","3605054","3605081","3605092","3608034","3605230","3608087",
    "3605270","3605271","3608088","3608089","3608090",
]

EXPORT_URL  = (
    "https://fuze.verizon.com/tracker/service/invoke/exportExcel"
    "?spm_tracker_id={tid}&includeGridFilters=No&exportType=csv&exportToGoogle=true"
)
LOGIN_PAGE  = "https://fuze.verizon.com/tracker/app/jsp/login/login.jsp"


def load_env(path: Path) -> dict:
    env = {}
    if not path.exists():
        return env
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def fetch_with_preauth(session: requests.Session, url: str, max_hops: int = 6) -> requests.Response:
    """Follow SiteMinder JavaScript pre-auth form redirects automatically."""
    from urllib.parse import urlencode, urljoin
    current = url
    for _ in range(max_hops):
        resp = session.get(current, timeout=60, allow_redirects=True)
        body = resp.content
        # Detect SiteMinder pre-auth page (JS form redirect)
        if b"pre_authn_form" in body or b"login-fragment-relay-response" in body:
            action_m = re.search(rb"action='([^']+)'", body)
            state_m  = re.search(rb"name=['\"]state['\"] value=['\"]([^'\"]+)['\"]", body)
            if action_m:
                action = action_m.group(1).decode()
                state  = state_m.group(1).decode() if state_m else ""
                params = urlencode({"uri": current, "state": state})
                current = urljoin(resp.url, action) + "?" + params
                continue
        return resp  # not a pre-auth page -- done
    return resp


def create_session(env: dict) -> requests.Session:
    session = requests.Session()
    session.verify = False
    session.headers["User-Agent"] = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )

    # Load session cookie from .env (FUZE_SESSION_COOKIE=NAME=value)
    raw_cookie = env.get("FUZE_SESSION_COOKIE", "").strip()
    if not raw_cookie:
        print("  ERROR: FUZE_SESSION_COOKIE not set in .env")
        print("  Steps to get it:")
        print("    1. Open Chrome and log in to fuze.verizon.com")
        print("    2. Press F12 -> Application tab -> Cookies -> https://fuze.verizon.com")
        print("    3. Find SMSESSION (or JSESSIONID), copy its Value")
        print("    4. Add to .env:  FUZE_SESSION_COOKIE=SMSESSION=<paste_value>")
        sys.exit(1)

    # Set cookie as a raw header
    session.headers["Cookie"] = raw_cookie
    print(f"  Cookie header set ({len(raw_cookie)} chars).")

    # Probe with pre-auth chain following
    probe_url = EXPORT_URL.format(tid="3603993")
    resp = fetch_with_preauth(session, probe_url)
    snippet = resp.content[:300]
    ct = resp.headers.get("Content-Type", "")
    is_csv = "text/csv" in ct or (b"," in snippet and b"<html" not in snippet.lower())
    if resp.status_code == 200 and is_csv:
        print("  Session OK - CSV download confirmed.\n")
    else:
        print(f"\n  Not getting CSV. HTTP {resp.status_code}  url={resp.url[:80]}")
        print(f"  Content-Type: {resp.headers.get('Content-Type','(none)')}")
        print(f"  First 300 bytes: {snippet}")
        print("\n  The SMSESSION cookie may have expired -- refresh it from Chrome DevTools.")
        sys.exit(1)

    return session


def download(session: requests.Session, tid: str) -> Path | None:
    # Reuse today's download if it already exists
    save_path = DOWNLOAD_DIR / f"{tid}.csv"
    if save_path.exists() and save_path.stat().st_size > 10:
        return save_path

    url = EXPORT_URL.format(tid=tid)
    try:
        resp = fetch_with_preauth(session, url)
        if resp.status_code != 200 or len(resp.content) < 10:
            return None
        ct = resp.headers.get("Content-Type", "")
        if "text/csv" not in ct and b"<html" in resp.content[:50].lower():
            return None  # still getting a login/error page
        save_path.write_bytes(resp.content)
        return save_path
    except Exception:
        return None


def analyze(csv_path: Path, tid: str) -> dict:
    try:
        with open(csv_path, newline="", encoding="utf-8-sig") as f:
            reader  = csv.DictReader(f)
            headers = list(reader.fieldnames or [])
            rows    = list(reader)
    except Exception as e:
        return {"error": str(e)}

    re_col  = next((h for h in headers if "real estate specialist" in h.lower()), None)
    a_cols  = [h for h in headers if h.strip().endswith("(A)")]
    my_rows = [r for r in rows if re_col and MY_NAME.lower() in (r.get(re_col) or "").lower()]
    sites   = [r.get("Site Name", "").strip() for r in my_rows if r.get("Site Name", "").strip()]

    return {
        "filename":   csv_path.name,
        "total_rows": len(rows),
        "kozora_rows": len(my_rows),
        "sites":      sites,
        "a_cols":     a_cols,
        "all_cols":   headers,
        "re_col":     re_col,
    }


def main():
    print("=" * 60)
    print("  FUZE Discovery")
    print(f"  {datetime.now():%Y-%m-%d %H:%M:%S}")
    print("=" * 60 + "\n")

    env     = load_env(ENV_FILE)
    session = create_session(env)

    results = []
    print(f"Downloading {len(TRACKER_IDS)} trackers...\n")

    for tid in TRACKER_IDS:
        print(f"  [{tid}] ", end="", flush=True)
        csv_path = download(session, tid)
        if not csv_path:
            print("X download failed")
            results.append({"tid": tid, "error": "download failed"})
            continue

        info = analyze(csv_path, tid)
        info["tid"] = tid

        if info.get("error"):
            print(f"X {info['error']}")
        elif info["kozora_rows"] == 0:
            print(f"0 Kozora rows  ({info['total_rows']} total)")
        else:
            print(f"OK {info['kozora_rows']} Kozora rows  |  (A) cols: {len(info['a_cols'])}")

        results.append(info)

    # ── Print and save report ──────────────────────────────────────────────────
    lines = [
        "=" * 60,
        f"  FUZE Discovery Report -- {datetime.now():%Y-%m-%d %H:%M}",
        "=" * 60,
        "",
        "TRACKERS WITH KOZORA SITES",
        "-" * 60,
    ]

    has_kozora = [r for r in results if r.get("kozora_rows", 0) > 0]
    no_kozora  = [r for r in results if r.get("kozora_rows", 0) == 0 and not r.get("error")]
    errors     = [r for r in results if r.get("error")]

    for r in has_kozora:
        lines.append(f"\nTracker {r['tid']}  ({r['filename']})")
        lines.append(f"  Kozora rows : {r['kozora_rows']} of {r['total_rows']}")
        if r["sites"]:
            for s in r["sites"]:
                lines.append(f"    - {s}")
        if r["a_cols"]:
            lines.append(f"  Action (A) columns:")
            for c in r["a_cols"]:
                lines.append(f"    > {c}")
        else:
            lines.append("  Action (A) columns: none found")
        lines.append(f"  RE column: {r.get('re_col', 'not found')}")

    lines += [
        "",
        "TRACKERS WITH NO KOZORA ROWS",
        "-" * 60,
    ]
    for r in no_kozora:
        lines.append(f"  {r['tid']}  ({r.get('filename','')})  -- {r['total_rows']} rows total")

    if errors:
        lines += ["", "ERRORS", "-" * 60]
        for r in errors:
            lines.append(f"  {r['tid']}  -- {r['error']}")

    lines += [
        "",
        f"Summary: {len(has_kozora)} trackers with Kozora sites, "
        f"{len(no_kozora)} without, {len(errors)} failed",
    ]

    report = "\n".join(lines)
    print("\n" + report)
    REPORT_FILE.write_text(report, encoding="utf-8")
    print(f"\nReport saved -> {REPORT_FILE}")
    os.startfile(str(REPORT_FILE))


if __name__ == "__main__":
    main()
