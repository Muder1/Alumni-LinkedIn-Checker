from pathlib import Path

from playwright.sync_api import sync_playwright

from logger import logger


PROFILE_PATH = "browser_profile"

Path("screenshots/top").mkdir(parents=True, exist_ok=True)
Path("screenshots/experience").mkdir(parents=True, exist_ok=True)


class LinkedInScraper:

    def __init__(self):

        self.playwright = None
        self.context = None
        self.page = None

    def start(self):

        logger.info("Starting Chrome...")

        self.playwright = sync_playwright().start()

        self.context = self.playwright.chromium.launch_persistent_context(
            PROFILE_PATH,
            channel="chrome",
            headless=False,
            viewport={"width": 1440, "height": 900}
        )

        self.page = self.context.new_page()

        logger.info("Chrome started successfully.")

    def open_profile(self, url):

        logger.info(f"Opening profile: {url}")

        self.page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=60000
        )

        self.page.wait_for_timeout(3000)

        logger.info("Profile loaded.")

    def capture_top(self, profile_id):

        filename = f"screenshots/top/{profile_id}.png"

        self.page.screenshot(path=filename)

        logger.info(f"Top screenshot saved: {filename}")

        return filename

    def capture_experience(self, profile_id, profile_url):

        experience_url = profile_url.rstrip("/") + "/details/experience/"

        logger.info("Opening Experience page...")

        self.page.goto(
            experience_url,
            wait_until="domcontentloaded",
            timeout=60000
        )

        self.page.wait_for_timeout(3000)

        filename = f"screenshots/experience/{profile_id}.png"

        self.page.screenshot(path=filename)

        logger.info(f"Experience screenshot saved: {filename}")

        return filename

    def close(self):

        logger.info("Closing browser...")

        if self.context:
            self.context.close()

        if self.playwright:
            self.playwright.stop()

        logger.info("Browser closed.")

    def capture_profile(self, profile_id, profile_url):

        try:

            self.open_profile(profile_url)

            top = self.capture_top(profile_id)

            experience = self.capture_experience(
                profile_id,
                profile_url
            )

            logger.info("Profile screenshots captured successfully.")

            return top, experience

        except Exception:

            logger.exception(
                f"Failed to capture screenshots for profile {profile_id}"
            )

            return None, None