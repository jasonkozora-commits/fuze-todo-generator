# FUZE To-Do Generator — Rules of Engagement

## Project Purpose
Automated to-do list for Jason Kozora (Real Estate Specialist, 5G Small Cell TN).
Downloads FUZE tracker CSVs via direct export URL, filters to Kozora's open action items,
and builds a clickable HTML checklist. No browser automation — uses `requests` only.

## File Structure
```
TO-DO Project/
  fuze_todo.py          Main script
  run_todo.bat          Double-click launcher
  tracker_config.csv    Tracker IDs + rules (edit this to add/configure trackers)
  .env                  Credentials (never commit or share)
  CLAUDE.md             This file
  todo_output.html      Generated output (opens automatically)
  downloads/YYYY-MM-DD/ Date-stamped CSV downloads
```

## FUZE URL Patterns
- Export CSV:   `https://fuze.verizon.com/tracker/service/invoke/exportExcel?spm_tracker_id={id}&includeGridFilters=No&exportType=csv&exportToGoogle=true`
- View tracker: `https://fuze.verizon.com/tracker/app/jsp/tracker/tracker-details-page.jsp?spm_tracker_id={id}`
- Login page:   `https://fuze.verizon.com/tracker/app/jsp/login/login.jsp`
- Login POST:   `https://fuze.verizon.com/tracker/j_spring_security_check` (Spring Security default)

## Authentication
- Credentials stored in `.env`: `FUZE_USERNAME` (5+2 format) and `FUZE_PASSWORD`
- Script does GET on login page first (picks up session cookie), then POSTs with `j_username`/`j_password`
- `verify=False` on all requests — Verizon SSL inspection proxy intercepts HTTPS
- Session is verified by probing tracker `2774343` before processing all trackers

### Finding the Login URL (if login fails)
1. Open Chrome DevTools (F12) → Network tab
2. Go to `https://fuze.verizon.com/tracker`
3. Enter credentials and click login
4. In Network tab, find the POST request (look for form submission)
5. Copy that URL and paste into `FUZE_LOGIN_URL=` in `.env`

## tracker_config.csv Columns
| Column | Required | Description |
|--------|----------|-------------|
| `tracker_id` | Yes | FUZE spm_tracker_id number |
| `tracker_name` | Recommended | Human-readable label shown in HTML output |
| `action_required` | Recommended | Plain English description of what needs to be done |
| `responsible_party` | Yes | `ME` or `OTHER` (defaults to ME if blank) |
| `other_party` | Optional | Name of the person responsible when party = OTHER |
| `action_column` | Optional | Exact (A) column name to check; leave blank to auto-detect first (A) column |

## Filtering Logic
- **ME**: Show if the action (A) column is blank — Jason needs to complete it directly
- **OTHER**: Show ONLY if action (A) column is blank AND forecast date is past due — Jason needs to follow up

Items for OTHER party are tagged "Follow Up" (amber badge) in the HTML output.

## HTML Output Rules
- Verizon red: `#cd040b` (topbar, badges, checkboxes, open-tracker button hover)
- Dark slate header: `#1e293b`
- Action chip: blue `#dbeafe / #1d4ed8`
- Follow-up badge: amber `#fef3c7 / #92400e`
- Checkboxes persist across browser sessions via localStorage (key prefix: `fuze_todo_v1_`)
- Tracker sections only appear if they have at least one open item

## Development Rules
1. **Ask clarifying questions before scripting** — confirm column names, filtering intent, and responsible party before writing new logic
2. **No browser automation** — all FUZE access uses `requests` + `.env` credentials
3. **Credentials never in code** — always loaded from `.env`
4. **`verify=False` on all requests** — required due to Verizon SSL inspection proxy
5. **Auto-detect (A) columns** — if `action_column` is blank in config, find the first column ending in `(A)`
6. **Preserve HTML styling** — keep Verizon red/dark-slate color scheme, no external CSS/JS dependencies
7. **Date format flexibility** — parse `%m/%d/%Y`, `%Y-%m-%d`, `%m/%d/%y`, `%m-%d-%Y`
8. **Encoding** — always open CSVs with `encoding="utf-8-sig"` to handle BOM

## Adding More Trackers
1. Open `tracker_config.csv` in Excel or Notepad
2. Add a new row with the `tracker_id`
3. Fill in `tracker_name`, `action_required`, and `responsible_party`
4. Save and run `run_todo.bat`

## Known Issues / History
- Browser automation (Playwright/Chrome/Edge) is fully blocked by Verizon enterprise policy
  — `--remote-debugging-pipe` flag is blocked at the policy level regardless of other flags
- Solution: direct `requests`-based download using export URL + .env credentials
- `verify=False` is intentional and required — do not remove it
