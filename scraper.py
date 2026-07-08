from playwright.sync_api import sync_playwright

PROFILE_PATH = "browser_profile"


def scrape_profile(url):

    with sync_playwright() as p:

        context = p.chromium.launch_persistent_context(
            PROFILE_PATH,
            headless=False,
            channel="chrome"
        )

        page = context.new_page()

        page.goto(url)

        page.wait_for_load_state("networkidle")

        input("Inspect page, then press Enter...")

        context.close()