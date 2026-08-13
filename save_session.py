"""
Run this once to save your FUZE login session.
After saving, run_todo.bat will work without any login prompts.
Re-run this if the session expires (run_todo.bat will tell you when it does).
"""

import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

BASE_DIR     = Path(__file__).parent
SESSION_FILE = BASE_DIR / "session" / "state.json"
SESSION_FILE.parent.mkdir(parents=True, exist_ok=True)

FUZE_URL = "https://fuze.verizon.com/tracker/app/jsp/home/home.jsp"


async def main():
    print("=" * 52)
    print("  FUZE Session Setup")
    print("=" * 52)
    print()
    print("  A Chrome window will open and navigate to FUZE.")
    print("  Log in normally (username, password, VPN, etc.).")
    print("  Come back here and press Enter when you are")
    print("  fully logged in and can see the FUZE home page.")
    print()
    input("  Press Enter to open the browser...")

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(
            channel="chrome",
            headless=False,
            args=["--start-maximized"],
        )
        ctx  = await browser.new_context(viewport={"width": 1600, "height": 900})
        page = await ctx.new_page()

        await page.goto(FUZE_URL, wait_until="domcontentloaded", timeout=60_000)
        print()
        print("  Browser is open. Log in to FUZE now.")
        print()
        input("  Press Enter HERE once you are logged in and can see FUZE...")

        await ctx.storage_state(path=str(SESSION_FILE))
        await browser.close()

    print()
    print("  Session saved!")
    print(f"  File: {SESSION_FILE}")
    print()
    print("  You can now run run_todo.bat — it will skip the login.")
    print("  If the session ever expires, just run save_session.bat again.")
    print()
    input("  Press Enter to close...")


if __name__ == "__main__":
    asyncio.run(main())
