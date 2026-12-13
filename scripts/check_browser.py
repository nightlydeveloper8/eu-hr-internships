"""Check the collector's Chromium runtime locally before starting a shard."""
from playwright.sync_api import sync_playwright


if __name__ == '__main__':
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=['--disable-dev-shm-usage'])
        try:
            page = browser.new_page()
            if page.evaluate('1 + 1') != 2:
                raise RuntimeError('Chromium failed the offline rendering check')
        finally:
            browser.close()
