import logging
import os
import time
from dataclasses import dataclass

from playwright.sync_api import Page, TimeoutError as PlaywrightTimeout, sync_playwright

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler("bot.log"), logging.StreamHandler()],
)
log = logging.getLogger("bot")


@dataclass(frozen=True)
class Config:
    base_url: str = os.environ.get("BOT_BASE_URL", "https://example.com")
    username: str = os.environ.get("BOT_USERNAME", "")
    password: str = os.environ.get("BOT_PASSWORD", "")
    headless: bool = os.environ.get("BOT_HEADLESS", "1") == "1"
    max_retries: int = int(os.environ.get("BOT_MAX_RETRIES", "3"))
    timeout_ms: int = int(os.environ.get("BOT_TIMEOUT_MS", "30000"))


def login(page: Page, cfg: Config) -> None:
    page.goto(cfg.base_url)
    page.get_by_label("Username").fill(cfg.username)
    page.get_by_label("Password").fill(cfg.password)
    page.get_by_role("button", name="Sign in").click()
    page.wait_for_load_state("networkidle")


def process_item(page: Page, cfg: Config, item: dict) -> None:
    page.goto(f"{cfg.base_url.rstrip('/')}/items/{item['id']}")
    page.get_by_role("button", name="Submit").click()
    page.get_by_text("Success").wait_for()


def with_retry(fn, retries: int, *args):
    for attempt in range(1, retries + 1):
        try:
            return fn(*args)
        except PlaywrightTimeout:
            log.warning("attempt %d/%d timed out", attempt, retries)
            if attempt == retries:
                raise
            time.sleep(2 * attempt)


def run(items: list[dict], cfg: Config) -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=cfg.headless)
        context = browser.new_context()
        context.set_default_timeout(cfg.timeout_ms)
        page = context.new_page()
        try:
            with_retry(login, cfg.max_retries, page, cfg)
            for item in items:
                try:
                    with_retry(process_item, cfg.max_retries, page, cfg, item)
                    log.info("item %s done", item["id"])
                except Exception:
                    log.exception("item %s failed", item["id"])
                    page.screenshot(path=f"error_{item['id']}.png")
        finally:
            context.close()
            browser.close()


if __name__ == "__main__":
    run([{"id": "1"}], Config())
