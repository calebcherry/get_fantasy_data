from __future__ import annotations

from pathlib import Path


def capture_keeper_page(
    *,
    url: str,
    output_path: Path,
    timeout_ms: int = 30000,
    headless: bool = False,
    channel: str = "chrome",
) -> None:
    try:
        from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError(
            "Playwright is not installed. Run `uv sync` before using capture."
        ) from exc

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=channel, headless=headless)
        page = browser.new_page()
        page.goto(url, wait_until="domcontentloaded")

        try:
            page.wait_for_selector("text=keeper $", timeout=timeout_ms)
        except PlaywrightTimeoutError:
            page.wait_for_selector("table", timeout=timeout_ms)

        page.wait_for_timeout(2000)
        output_path.write_text(page.content(), encoding="utf-8")
        browser.close()

