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

# (display name, last-name filter, url slug, tab label)
RE_SPECIALISTS = [
    ("Jason Kozora",     "Kozora",      "kozora",      "Jason"),
    ("Monica Reyes",     "Reyes",       "reyes",       "Monica"),
    ("Ronak Patel",      "Patel",       "patel",       "Ronak"),
    ("Sapna Mohanan",    "Mohanan",     "mohanan",     "Sapna"),
    ("Tania Fusco",      "Fusco",       "fusco",       "Tania"),
    ("Ismael Belkadi",   "Belkadi",     "belkadi",     "Ismael"),
    ("Jean Musa",        "Musa",        "musa",        "Jean"),
    ("James Hildebrand", "Hildebrand",  "hildebrand",  "James"),
    ("Gayle Sorgenfrei", "Sorgenfrei",  "sorgenfrei",  "Gayle"),
    ("Tuan Hoang",       "Hoang",       "hoang",       "Tuan"),
    ("Rose Ann Ahlgren", "Ahlgren",     "ahlgren",     "Rose Ann"),
]
TODAY = date.today()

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


def process_csv(csv_path: Path, config: dict) -> dict[str, list]:
    """Returns {spec_display_name: [todo_items]} for all RE specialists."""
    empty = {spec[0]: [] for spec in RE_SPECIALISTS}

    tid         = config["tracker_id"].strip()
    name        = config.get("tracker_name", "").strip() or f"Tracker {tid}"
    action_desc = config.get("action_required", "").strip()
    responsible = config.get("responsible_party", "RE Spec").strip()
    col_hint    = config.get("action_column", "").strip()
    tracker_url = config.get("tracker_link", "").strip()
    csv_file    = config.get("csv_filename", "").strip()
    program     = config.get("program", "BTS Macro").strip() or "BTS Macro"
    is_re_spec  = responsible.startswith("RE Spec")

    try:
        with open(csv_path, newline="", encoding="utf-8-sig") as f:
            reader  = csv.DictReader(f)
            headers = list(reader.fieldnames or [])
            rows    = list(reader)
    except Exception as e:
        print(f"      X Read error: {e}")
        return empty

    if not headers:
        return empty

    re_col = _find_col(headers, "real estate specialist")
    if not re_col:
        print(f"      !  No 'Real Estate Specialist' column -- skipping")
        return empty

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
        return empty

    forecast_col = action_col.replace("(A)", "(F)")
    if forecast_col not in headers:
        forecast_col = None

    todos_by_spec: dict[str, list] = {spec[0]: [] for spec in RE_SPECIALISTS}

    for row in rows:
        re_val = (row.get(re_col) or "").lower()
        for spec_name, spec_filter, spec_slug, _ in RE_SPECIALISTS:
            if spec_filter.lower() not in re_val:
                continue
            if not _blank(row.get(action_col, "")):
                continue

            forecast = (row.get(forecast_col, "") if forecast_col else "").strip()

            if not is_re_spec:
                fc_date = _parse_date(forecast) if forecast else None
                if not fc_date or fc_date > TODAY:
                    continue

            project_id = row.get("FUZE Project ID", row.get("Project ID", "")).strip()
            site_name  = row.get("Site Name", "").strip()
            item_id    = f"{spec_slug}_{tid}_{project_id}_{re.sub(r'[^a-zA-Z0-9]', '_', action_col)}"

            todos_by_spec[spec_name].append({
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
                "spec_slug":    spec_slug,
            })

    return todos_by_spec


# ── HTML generation ────────────────────────────────────────────────────────────
def _build_program_sections(todos: list) -> str:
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

    html = ""
    for prog, trackers in by_program.items():
        prog_count = sum(len(d["items"]) for d in trackers.values())
        tracker_html = ""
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
                  <a class="open-btn" href="{item['tracker_url']}" target="_blank">Open</a>
                </div>
                <div class="row-detail">
                  <span class="detail-action">{item['action']}</span>
                </div>"""

            tracker_html += f"""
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

        html += f"""
        <div class="program-group">
          <div class="program-header">
            <span class="program-title">{prog}</span>
            <span class="program-badge">{prog_count} item{'s' if prog_count != 1 else ''}</span>
          </div>
          {tracker_html}
        </div>"""
    return html


def build_html(todos_by_spec: dict[str, list]) -> str:
    now         = datetime.now().strftime("%B %d, %Y  %I:%M %p")
    grand_total = sum(len(items) for items in todos_by_spec.values())

    # Tab buttons
    tab_btns = f'<button class="tab-btn" data-tab="all" onclick="switchTab(\'all\')">All <span class="tab-badge">{grand_total}</span></button>'
    for spec_name, _, slug, label in RE_SPECIALISTS:
        count = len(todos_by_spec.get(spec_name, []))
        tab_btns += f'<button class="tab-btn" data-tab="{slug}" onclick="switchTab(\'{slug}\')">{label} <span class="tab-badge">{count}</span></button>'

    # Per-specialist content divs
    content_divs = ""
    for spec_name, _, slug, label in RE_SPECIALISTS:
        todos    = todos_by_spec.get(spec_name, [])
        sections = _build_program_sections(todos)
        if not sections:
            sections = f'<div class="empty">&#10003; All caught up! No pending items for {label}.</div>'
        content_divs += f'<div id="content-{slug}" class="tab-content" data-slug="{slug}" style="display:none">{sections}</div>\n'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>FUZE To-Do List</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:"Segoe UI",Arial,sans-serif;background:#f3f4f6;color:#111;font-size:14px}}
.topbar{{background:#cd040b;color:#fff;padding:14px 28px;display:flex;justify-content:space-between;align-items:center}}
.topbar h1{{font-size:1.05rem;font-weight:700}}
.ts{{font-size:.75rem;opacity:.85;margin-top:3px}}
.tab-bar{{background:#fff;border-bottom:2px solid #e5e7eb;padding:0 16px;display:flex;overflow-x:auto;-webkit-overflow-scrolling:touch;scrollbar-width:none}}
.tab-bar::-webkit-scrollbar{{display:none}}
.tab-btn{{padding:12px 14px;border:none;background:none;cursor:pointer;font-size:.82rem;font-weight:600;color:#6b7280;border-bottom:3px solid transparent;margin-bottom:-2px;white-space:nowrap;transition:color .15s,border-color .15s;flex-shrink:0}}
.tab-btn:hover{{color:#1e293b}}
.tab-btn.active{{color:#cd040b;border-bottom-color:#cd040b}}
.tab-badge{{background:#e5e7eb;color:#374151;border-radius:10px;padding:1px 7px;font-size:.68rem;margin-left:4px;font-weight:700}}
.tab-btn.active .tab-badge{{background:#fecaca;color:#991b1b}}
.stats{{display:flex;gap:28px;padding:12px 28px;background:#fff;border-bottom:1px solid #e5e7eb;flex-wrap:wrap}}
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
.empty{{text-align:center;padding:48px;color:#6b7280;font-size:1rem}}
</style>
</head>
<body>
<div class="topbar">
  <div><h1>FUZE To-Do List</h1><div class="ts">Generated {now}</div></div>
  <button class="clr" onclick="clearAll()">Clear Checks</button>
</div>
<div class="tab-bar">{tab_btns}</div>
<div class="stats">
  <div class="stat"><b id="s-total">—</b><small>Total Items</small></div>
  <div class="stat"><b id="s-pending">—</b><small>Pending</small></div>
  <div class="stat"><b id="s-done">0</b><small>Checked Off</small></div>
</div>
<div class="wrap">{content_divs}</div>
<script>
const P='fuze_todo_v3_';
let activeTab='kozora';

function switchTab(slug){{
  activeTab=slug;
  document.querySelectorAll('.tab-content').forEach(d=>{{d.style.display='none';}});
  document.querySelectorAll('.tab-btn').forEach(b=>b.classList.remove('active'));
  if(slug==='all'){{
    document.querySelectorAll('.tab-content').forEach(d=>{{d.style.display='block';}});
  }}else{{
    const el=document.getElementById('content-'+slug);
    if(el) el.style.display='block';
  }}
  document.querySelector('[data-tab="'+slug+'"]')?.classList.add('active');
  localStorage.setItem('fuze_todo_active_tab',slug);
  recount();
}}

function recount(){{
  let rows;
  if(activeTab==='all'){{
    rows=Array.from(document.querySelectorAll('.tab-content .row'));
  }}else{{
    const el=document.getElementById('content-'+activeTab);
    rows=el?Array.from(el.querySelectorAll('.row')):[];
  }}
  const done=rows.filter(r=>r.classList.contains('done')).length;
  document.getElementById('s-total').textContent=rows.length;
  document.getElementById('s-pending').textContent=rows.length-done;
  document.getElementById('s-done').textContent=done;
}}

function toggle(id,v){{
  localStorage.setItem(P+id,v?'1':'0');
  document.getElementById('row-'+id)?.classList.toggle('done',v);
  recount();
}}

function clearAll(){{
  if(!confirm('Clear all checkmarks for this view?'))return;
  const prefix=P+(activeTab==='all'?'':activeTab+'_');
  Object.keys(localStorage).filter(k=>k.startsWith(prefix)).forEach(k=>localStorage.removeItem(k));
  const scope=activeTab==='all'?document:document.getElementById('content-'+activeTab);
  if(!scope)return;
  scope.querySelectorAll('[id^="cb-"]').forEach(cb=>{{
    cb.checked=false;
    document.getElementById('row-'+cb.id.slice(3))?.classList.remove('done');
  }});
  recount();
}}

document.addEventListener('DOMContentLoaded',()=>{{
  document.querySelectorAll('[id^="cb-"]').forEach(cb=>{{
    const id=cb.id.slice(3);
    if(localStorage.getItem(P+id)==='1'){{
      cb.checked=true;
      document.getElementById('row-'+id)?.classList.add('done');
    }}
  }});
  const saved=localStorage.getItem('fuze_todo_active_tab')||'kozora';
  switchTab(saved);
}});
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

    todos_by_spec: dict[str, list] = {spec[0]: [] for spec in RE_SPECIALISTS}

    print("[1/2] Downloading and processing CSVs...")
    for config in configs:
        tid  = config["tracker_id"].strip()
        name = config.get("tracker_name", "").strip() or f"Tracker {tid}"
        if not config.get("action_column", "").strip():
            continue
        print(f"  [{tid}] {name[:55]}")
        csv_path = download_csv(session, tid)
        if csv_path:
            by_spec = process_csv(csv_path, config)
            total   = sum(len(v) for v in by_spec.values())
            print(f"      -> {total} action item(s)")
            for spec_name, items in by_spec.items():
                todos_by_spec[spec_name].extend(items)

    grand_total = sum(len(v) for v in todos_by_spec.values())
    print(f"\n[2/2] Building HTML...")
    print(f"  Total items across all specialists: {grand_total}")
    for spec_name, _, _, label in RE_SPECIALISTS:
        count = len(todos_by_spec[spec_name])
        if count:
            print(f"    {label}: {count}")

    html = build_html(todos_by_spec)
    OUTPUT_HTML.write_text(html, encoding="utf-8")
    print(f"  Output -> {OUTPUT_HTML}")
    os.startfile(str(OUTPUT_HTML))
    print("\n  Done.")


if __name__ == "__main__":
    main()
