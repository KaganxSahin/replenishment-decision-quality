"""Capture final Week 8 evidence: live dashboard screenshots and CLI/test output."""
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets" / "screenshots"
EVIDENCE = ROOT / "evidence" / "week-08"
ASSETS.mkdir(parents=True, exist_ok=True)
EVIDENCE.mkdir(parents=True, exist_ok=True)

# Real CLI and test output (captured text).
with (EVIDENCE / "cli-run.txt").open("w", encoding="utf-8") as f:
    subprocess.run([sys.executable, "-m", "src.rdq", "--seed", "42"], cwd=ROOT, stdout=f, check=True)
with (EVIDENCE / "tests.txt").open("w", encoding="utf-8") as f:
    subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT, check=True)
print("CLI and test output captured.")

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width": 1600, "height": 1000})
    page.goto("http://127.0.0.1:8501", wait_until="domcontentloaded")
    page.wait_for_selector("text=WAPE", timeout=180000)
    time.sleep(3)
    page.screenshot(path=str(ASSETS / "dashboard-overview.png"))
    print("Overview captured.")

    page.locator("text=Segment metrics").scroll_into_view_if_needed()
    time.sleep(3)
    page.screenshot(path=str(ASSETS / "dashboard-details.png"))
    print("Cause summary and segment metrics captured.")

    # Filter to a single store: focus the multiselect input and remove
    # selected chips with Backspace (all stores are selected by default).
    store_filter = page.locator('[data-testid="stMultiSelect"]').first
    store_filter.scroll_into_view_if_needed()
    store_filter.locator("input").click()
    for _ in range(9):
        page.keyboard.press("Backspace")
        time.sleep(0.4)
    page.keyboard.press("Escape")
    time.sleep(8)
    page.wait_for_selector("text=WAPE", timeout=60000)
    page.evaluate("window.scrollTo(0, 0)")
    time.sleep(2)
    page.screenshot(path=str(ASSETS / "dashboard-filtered.png"))
    chips = page.locator('[data-testid="stMultiSelect"]').first.locator('[data-baseweb="tag"]').all_inner_texts()
    print("Filtered view captured; remaining store chips:", chips)
    browser.close()
print("All dashboard screenshots saved to", ASSETS)
