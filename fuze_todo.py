"""
FUZE To-Do Generator
Downloads tracker CSVs via direct export URL using stored session cookie.
"""

import csv
import os
import re
import sys
import warnings
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlencode, urljoin

import requests

warnings.filterwarnings("ignore", message="Unverified HTTPS request")

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR        = Path(__file__).parent
ENV_FILE        = BASE_DIR / ".env"
TRACKERS_CONFIG = BASE_DIR / "tracker_config.csv"
OUTPUT_HTML     = BASE_DIR / "todo_output.html"
TODAY_STR       = datetime.now().strftime("%Y-%m-%d")
DOWNLOAD_DIR    = BASE_DIR / "downloads" / TODAY_STR
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

MY_NAME = "Kozora"
TODAY   = date.today()

EXPORT_URL = (
    "https://fuze.verizon.com/tracker/service/invoke/exportExcel"
    "?spm_tracker_id={tid}&includeGridFilters=No&exportType=csv&exportToGoogle=true"
)


# ── .env loader ────────────────────────────────────────────────────────────────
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


# ── SiteMinder pre-auth redirect follower ─────────────────────────────────────
def fetch_with_preauth(session: requests.Session, url: str, max_hops: int = 6) -> requests.Response:
    current = url
    for _ in range(max_hops):
        resp = session.get(current, timeout=60, allow_redirects=True)
        body = resp.content
        if b"pre_authn_form" in body or b"login-fragment-relay-response" in body:
            action_m = re.search(rb"action='([^']+)'", body)
            state_m  = re.search(rb"name=['\"]state['\"] value=['\"]([^'\"]+)['\"]", body)
            if action_m:
                action = action_m.group(1).decode()
                state  = state_m.group(1).decode() if state_m else ""
                params = urlencode({"uri": current, "state": state})
                current = urljoin(resp.url, action) + "?" + params
                continue
        return resp
    return resp


# ── Session ────────────────────────────────────────────────────────────────────
def create_session(env: dict) -> requests.Session:
    raw_cookie = env.get("FUZE_SESSION_COOKIE", "").strip()
    if not raw_cookie:
        print("ERROR: FUZE_SESSION_COOKIE not set in .env")
        print("  1. Open Chrome and log in to fuze.verizon.com")
        print("  2. Press F12 -> Network tab -> click any fuze.verizon.com request")
        print("  3. In Request Headers, find 'cookie:' and copy the entire value")
        print("  4. Add to .env:  FUZE_SESSION_COOKIE=<paste here>")
        sys.exit(1)

    session = requests.Session()
    session.verify = False  # Verizon SSL inspection proxy -- do not remove
    session.headers["User-Agent"] = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    session.headers["Cookie"] = raw_cookie
    print(f"  Cookie set ({len(raw_cookie)} chars).")

    probe_url = EXPORT_URL.format(tid="2774343")
    resp = fetch_with_preauth(session, probe_url)
    ct   = resp.headers.get("Content-Type", "")
    snippet = resp.content[:300]
    is_csv = "text/csv" in ct or (b"," in snippet and b"<html" not in snippet.lower())

    if resp.status_code == 200 and is_csv:
        print("  Session OK - CSV download confirmed.\n")
    else:
        print(f"\n  Not getting CSV. HTTP {resp.status_code}")
        print(f"  Content-Type: {ct}")
        print(f"  First 300 bytes: {snippet}")
        print("\n  The session cookie may have expired -- copy a fresh one from Chrome DevTools.")
        sys.exit(1)

    return session


# ── Tracker config ─────────────────────────────────────────────────────────────
def load_tracker_config() -> list[dict]:
    if not TRACKERS_CONFIG.exists():
        print(f"ERROR: {TRACKERS_CONFIG} not found.")
        sys.exit(1)
    with open(TRACKERS_CONFIG, newline="", encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if r.get("tracker_id", "").strip()]
    if not rows:
        print("ERROR: tracker_config.csv has no tracker IDs.")
        sys.exit(1)
    return rows


# ── Download ───────────────────────────────────────────────────────────────────
def download_csv(session: requests.Session, tracker_id: str) -> Path | None:
    save_path = DOWNLOAD_DIR / f"{tracker_id}.csv"
    if save_path.exists():
        print(f"      (cached {save_path.stat().st_size} bytes)")
        return save_path

    url = EXPORT_URL.format(tid=tracker_id)
    try:
        resp = fetch_with_preauth(session, url)
        if resp.status_code != 200:
            print(f"      X HTTP {resp.status_code}")
            return None
        ct      = resp.headers.get("Content-Type", "")
        snippet = resp.content[:300]
        if "text/csv" not in ct and b"<html" in snippet.lower():
            print(f"      X got HTML (session expired?)")
            return None
        # Empty response (bare newline) = tracker has no rows -- that's fine
        if len(resp.content) <= 2:
            print(f"      OK (empty -- no rows in tracker)")
            save_path.write_bytes(resp.content)
            return save_path
        save_path.write_bytes(resp.content)
        print(f"      OK {len(resp.content):,} bytes")
        return save_path
    except requests.RequestException as e:
        print(f"      X {e}")
        return None


# ── CSV processing ─────────────────────────────────────────────────────────────
def _blank(val: str) -> bool:
    return not val or val.strip() in ("", "01/01/1900", "1/1/1900")


def _parse_date(s: str) -> date | None:
    for fmt in ("%m/%d/%Y", "%Y-%m-%d", "%m/%d/%y", "%m-%d-%Y"):
        try:
            return datetime.strptime(s.strip(), fmt).date()
        except ValueError:
            continue
    return None


def _find_col(headers: list, hint: str) -> str | None:
    h_lower = hint.lower()
    for h in headers:
        if h.lower() == h_lower:
            return h
    for h in headers:
        if h_lower in h.lower():
            return h
    return None


def process_csv(csv_path: Path, config: dict) -> list:
    tid         = config["tracker_id"].strip()
    name        = config.get("tracker_name", "").strip() or f"Tracker {tid}"
    action_desc = config.get("action_required", "").strip()
    responsible = config.get("responsible_party", "RE Spec").strip()
    col_hint    = config.get("action_column", "").strip()
    tracker_url = config.get("tracker_link", "").strip()
    csv_file    = config.get("csv_filename", "").strip()
    program     = config.get("program", "BTS Macro").strip() or "BTS Macro"

    # RE Spec (or RE Spec-led) → surface whenever action column is blank
    # Anyone else → surface only when forecast date is past due (follow-up needed)
    is_re_spec = responsible.startswith("RE Spec")

    try:
        with open(csv_path, newline="", encoding="utf-8-sig") as f:
            reader  = csv.DictReader(f)
            headers = list(reader.fieldnames or [])
            rows    = list(reader)
    except Exception as e:
        print(f"      X Read error: {e}")
        return []

    if not headers:
        return []  # empty tracker -- no rows

    re_col = _find_col(headers, "real estate specialist")
    if not re_col:
        print(f"      !  No 'Real Estate Specialist' column -- skipping")
        return []

    if col_hint:
        action_col = _find_col(headers, col_hint)
        if not action_col:
            print(f"      !  action_column '{col_hint}' not found -- auto-detecting")
            action_col = None
    else:
        action_col = None

    if not action_col:
        action_col = next((h for h in headers if h.strip().endswith("(A)")), None)

    if not action_col:
        print(f"      !  No (A) action column found -- skipping")
        return []

    forecast_col = action_col.replace("(A)", "(F)")
    if forecast_col not in headers:
        forecast_col = None

    my_rows = [r for r in rows if MY_NAME.lower() in (r.get(re_col) or "").lower()]
    todos   = []

    for row in my_rows:
        if not _blank(row.get(action_col, "")):
            continue

        forecast = (row.get(forecast_col, "") if forecast_col else "").strip()

        if not is_re_spec:
            fc_date = _parse_date(forecast) if forecast else None
            if not fc_date or fc_date > TODAY:
                continue

        project_id = row.get("FUZE Project ID", row.get("Project ID", "")).strip()
        site_name  = row.get("Site Name", "").strip()
        item_id    = f"{tid}_{project_id}_{re.sub(r'[^a-zA-Z0-9]', '_', action_col)}"

        todos.append({
            "tracker_id":   tid,
            "tracker_name": name,
            "tracker_url":  tracker_url,
            "csv_file":     csv_file,
            "program":      program,
            "project_id":   project_id,
            "site_name":    site_name,
            "action":       action_desc or re.sub(r"\s*\(A\)\s*$", "", action_col).strip(),
            "action_col":   action_col,
            "forecast":     forecast if not _blank(forecast) else "",
            "responsible":  responsible,
            "is_followup":  not is_re_spec,
            "item_id":      item_id,
        })

    return todos


# ── HTML generation ────────────────────────────────────────────────────────────
def build_html(todos: list) -> str:
    now = datetime.now().strftime("%B %d, %Y  %I:%M %p")

    # Group by program, then by tracker within each program
    by_program: dict[str, dict] = {}
    for t in todos:
        prog = t["program"]
        tid  = t["tracker_id"]
        if prog not in by_program:
            by_program[prog] = {}
        if tid not in by_program[prog]:
            by_program[prog][tid] = {
                "name":  t["tracker_name"],
                "url":   t["tracker_url"],
                "csv":   t["csv_file"],
                "tid":   tid,
                "items": [],
            }
        by_program[prog][tid]["items"].append(t)

    sections = ""
    for prog, trackers in by_program.items():
        prog_count = sum(len(d["items"]) for d in trackers.values())
        tracker_sections = ""
        for data in trackers.values():
            rows_html = ""
            for item in data["items"]:
                fc_html  = f'<span class="fc">Forecast: {item["forecast"]}</span>' if item["forecast"] else ""
                tag_html = (f'<span class="resp follow-up">Follow Up &rsaquo; {item["responsible"]}</span>'
                            if item["is_followup"] else
                            f'<span class="resp re-spec">{item["responsible"]}</span>')
                pid_html = f'<span class="pid">#{item["project_id"]}</span>' if item["project_id"] else ""
                rows_html += f"""
                <div class="row" id="row-{item['item_id']}">
                  <input type="checkbox" id="cb-{item['item_id']}"
                         onchange="toggle('{item['item_id']}',this.checked)">
                  <label for="cb-{item['item_id']}">
                    <span class="site">{item['site_name'] or '(no site name)'}</span>
                    {pid_html}
                    <span class="chip">{item['action_col']}</span>
                    {tag_html}{fc_html}
                  </label>
                  <a class="open-btn" href="{item['tracker_url']}" target="_blank">Open Tracker</a>
                </div>
                <div class="row-detail">
                  <span class="detail-action">{item['action']}</span>
                </div>"""

            tracker_sections += f"""
            <section>
              <header>
                <div class="hdr-left">
                  <a href="{data['url']}" target="_blank">{data['name']}</a>
                  <span class="hdr-meta">ID: {data['tid']} &nbsp;|&nbsp; {data['csv']}</span>
                </div>
                <span class="badge">{len(data['items'])}</span>
              </header>
              <div class="rows">{rows_html}</div>
            </section>"""

        sections += f"""
        <div class="program-group">
          <div class="program-header">
            <span class="program-title">{prog}</span>
            <span class="program-badge">{prog_count} item{'s' if prog_count != 1 else ''}</span>
          </div>
          {tracker_sections}
        </div>"""

    if not todos:
        sections = '<div class="empty">No pending items found for Kozora -- all caught up!</div>'

    followup_count = sum(1 for t in todos if t["is_followup"])
    action_count   = len(todos) - followup_count

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>FUZE To-Do -- Jason Kozora</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:"Segoe UI",Arial,sans-serif;background:#f3f4f6;color:#111;font-size:14px}}
.topbar{{background:#cd040b;color:#fff;padding:14px 28px;display:flex;justify-content:space-between;align-items:center}}
.topbar h1{{font-size:1.05rem;font-weight:700}}
.ts{{font-size:.75rem;opacity:.85;margin-top:3px}}
.stats{{display:flex;gap:28px;padding:14px 28px;background:#fff;border-bottom:1px solid #e5e7eb;flex-wrap:wrap}}
.stat b{{display:block;font-size:1.5rem;font-weight:700;color:#cd040b}}
.stat small{{font-size:.7rem;color:#6b7280;text-transform:uppercase;letter-spacing:.5px}}
.wrap{{max-width:1100px;margin:22px auto;padding:0 16px}}
section{{background:#fff;border-radius:8px;margin-bottom:16px;box-shadow:0 1px 3px rgba(0,0,0,.09);overflow:hidden}}
header{{background:#1e293b;color:#fff;padding:10px 18px;display:flex;align-items:center;gap:10px}}
.hdr-left{{display:flex;flex-direction:column;gap:2px;flex:1;min-width:0}}
header a{{color:#fca5a5;text-decoration:none;font-weight:600;font-size:.88rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
header a:hover{{text-decoration:underline}}
.hdr-meta{{font-size:.68rem;color:#94a3b8}}
.badge{{background:#cd040b;border-radius:10px;padding:1px 8px;font-size:.7rem;flex-shrink:0}}
.rows{{padding:4px 0}}
.row{{padding:9px 18px 4px;display:flex;align-items:center;gap:10px;border-bottom:none;transition:background .12s}}
.row-detail{{padding:0 18px 9px 43px;font-size:.72rem;color:#6b7280;border-bottom:1px solid #f1f5f9;line-height:1.4}}
.row-detail:last-child{{border-bottom:none}}
.row:hover,.row:hover+.row-detail{{background:#fafbfc}}
.row.done label,.row.done+.row-detail{{opacity:.4;text-decoration:line-through}}
.row input[type=checkbox]{{width:15px;height:15px;cursor:pointer;flex-shrink:0;accent-color:#cd040b}}
.row label{{flex:1;display:flex;flex-wrap:wrap;gap:6px;align-items:center;cursor:pointer}}
.site{{font-weight:600;min-width:160px}}
.pid{{color:#6b7280;font-size:.75rem;font-family:monospace}}
.chip{{background:#dbeafe;color:#1d4ed8;border-radius:4px;padding:2px 7px;font-size:.72rem;white-space:nowrap}}
.resp{{border-radius:4px;padding:2px 7px;font-size:.72rem;white-space:nowrap}}
.re-spec{{background:#dcfce7;color:#166534}}
.follow-up{{background:#fef3c7;color:#92400e}}
.fc{{color:#9ca3af;font-size:.72rem}}
.open-btn{{color:#cd040b;border:1px solid currentColor;border-radius:4px;padding:2px 9px;font-size:.72rem;text-decoration:none;white-space:nowrap;flex-shrink:0}}
.open-btn:hover{{background:#cd040b;color:#fff}}
.clr{{background:none;border:1px solid rgba(255,255,255,.55);color:#fff;border-radius:4px;padding:5px 13px;cursor:pointer;font-size:.75rem}}
.clr:hover{{background:rgba(255,255,255,.18)}}
.program-group{{margin-bottom:28px}}
.program-header{{display:flex;align-items:center;gap:12px;padding:8px 4px;margin-bottom:8px;border-bottom:2px solid #1e293b}}
.program-title{{font-size:.95rem;font-weight:700;color:#1e293b;text-transform:uppercase;letter-spacing:.5px}}
.program-badge{{background:#1e293b;color:#fff;border-radius:10px;padding:2px 10px;font-size:.7rem}}
.empty{{text-align:center;padding:48px;color:#6b7280}}
</style>
</head>
<body>
<div class="topbar">
  <div><h1>FUZE To-Do -- Jason Kozora</h1><div class="ts">Generated {now}</div></div>
  <button class="clr" onclick="clearAll()">Clear All Checks</button>
</div>
<div class="stats">
  <div class="stat"><b id="s-total">{len(todos)}</b><small>Total Items</small></div>
  <div class="stat"><b id="s-pending">{len(todos)}</b><small>Pending</small></div>
  <div class="stat"><b id="s-done">0</b><small>Checked Off</small></div>
  <div class="stat"><b>{action_count}</b><small>RE Spec Actions</small></div>
  <div class="stat"><b>{followup_count}</b><small>Follow-Ups Due</small></div>
</div>
<div class="wrap">{sections}</div>
<script>
const P='fuze_todo_v2_';
function toggle(id,v){{localStorage.setItem(P+id,v?'1':'0');document.getElementById('row-'+id)?.classList.toggle('done',v);recount();}}
function recount(){{const t=document.querySelectorAll('.row').length,d=document.querySelectorAll('.row.done').length;document.getElementById('s-total').textContent=t;document.getElementById('s-pending').textContent=t-d;document.getElementById('s-done').textContent=d;}}
function clearAll(){{if(!confirm('Clear all checkmarks?'))return;document.querySelectorAll('[id^="cb-"]').forEach(cb=>{{cb.checked=false;const id=cb.id.slice(3);localStorage.removeItem(P+id);document.getElementById('row-'+id)?.classList.remove('done');}});recount();}}
document.addEventListener('DOMContentLoaded',()=>{{document.querySelectorAll('[id^="cb-"]').forEach(cb=>{{const id=cb.id.slice(3);if(localStorage.getItem(P+id)==='1'){{cb.checked=true;document.getElementById('row-'+id)?.classList.add('done');}}}});recount();}});
</script>
</body>
</html>"""


# ── Main ───────────────────────────────────────────────────────────────────────
def main():
    print("=" * 58)
    print("  FUZE To-Do Generator")
    print(f"  {datetime.now():%Y-%m-%d %H:%M:%S}")
    print("=" * 58)

    env     = load_env(ENV_FILE)
    session = create_session(env)
    configs = load_tracker_config()
    print(f"  {len(configs)} tracker(s) in config\n")

    all_todos: list = []
    print("[1/2] Downloading and processing CSVs...")
    for config in configs:
        tid  = config["tracker_id"].strip()
        name = config.get("tracker_name", "").strip() or f"Tracker {tid}"
        # Skip known-empty placeholders (no action column configured)
        if "[No Kozora" in name or not config.get("action_column", "").strip():
            continue
        print(f"  [{tid}] {name[:55]}")
        csv_path = download_csv(session, tid)
        if csv_path:
            items = process_csv(csv_path, config)
            print(f"      -> {len(items)} action item(s)")
            all_todos.extend(items)

    print(f"\n[2/2] Building HTML...")
    print(f"  Total items: {len(all_todos)}")
    html = build_html(all_todos)
    OUTPUT_HTML.write_text(html, encoding="utf-8")
    print(f"  Output -> {OUTPUT_HTML}")
    os.startfile(str(OUTPUT_HTML))
    print("\n  Done.")


if __name__ == "__main__":
    main()
