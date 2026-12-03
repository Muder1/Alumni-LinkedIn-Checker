
from pathlib import Path

from playwright.sync_api import sync_playwright

from logger import logger
from config import PROFILE_PATH


# Screenshot directories
Path("screenshots/top").mkdir(parents=True, exist_ok=True)
Path("screenshots/experience").mkdir(parents=True, exist_ok=True)
Path("screenshots/education").mkdir(parents=True, exist_ok=True)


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

        logger.info(f"Opening LinkedIn page: {url}")

        self.page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=60000
        )

        self.page.wait_for_timeout(3000)

        logger.info("Page loaded.")

    def capture_top(self, profile_id):

        filename = f"screenshots/top/{profile_id}.png"

        self.page.screenshot(path=filename)

        logger.info(f"Top screenshot saved: {filename}")

        return filename

    def scroll_to_load_all(self):

        """
        Scroll through the page to trigger lazy loading
        of LinkedIn entries.
        """

        logger.info("Scrolling to load all LinkedIn entries...")

        stable_count = 0
        previous_height = 0

        for _ in range(50):

            height = self.page.evaluate(
                "document.documentElement.scrollHeight"
            )

            self.page.evaluate(
                "window.scrollBy(0, window.innerHeight * 0.75)"
            )

            self.page.wait_for_timeout(700)

            new_height = self.page.evaluate(
                "document.documentElement.scrollHeight"
            )

            current_position = self.page.evaluate(
                "window.scrollY + window.innerHeight"
            )

            if (
                current_position >= new_height - 50
                and new_height == previous_height
            ):
                stable_count += 1
            else:
                stable_count = 0

            if stable_count >= 3:
                break

            previous_height = new_height

        # Return to the top before taking the screenshot
        self.page.evaluate("window.scrollTo(0, 0)")

        self.page.wait_for_timeout(1000)

        logger.info("Page scrolling completed.")

    def capture_section(self, profile_id, profile_url, section):

        """
        Capture the complete Experience or Education section.
        """

        if section not in ("experience", "education"):
            raise ValueError(f"Invalid LinkedIn section: {section}")

        section_url = (
            profile_url.rstrip("/")
            + f"/details/{section}/"
        )

        logger.info(f"Opening {section.capitalize()} page...")

        self.open_profile(section_url)

        # Load entries below the fold
        self.scroll_to_load_all()

        filename = f"screenshots/{section}/{profile_id}.png"

        # Capture the complete page
        self.page.screenshot(
            path=filename,
            full_page=True
        )

        logger.info(
            f"{section.capitalize()} screenshot saved: {filename}"
        )

        return filename

    def capture_experience(self, profile_id, profile_url):

        return self.capture_section(
            profile_id,
            profile_url,
            "experience"
        )

    def capture_education(self, profile_id, profile_url):

        return self.capture_section(
            profile_id,
            profile_url,
            "education"
        )

    def capture_history(self, profile_id, profile_url):

        """
        Capture both complete Experience and Education sections.
        """

        try:

            experience = self.capture_experience(
                profile_id,
                profile_url
            )

            education = self.capture_education(
                profile_id,
                profile_url
            )

            logger.info(
                f"Experience and Education captured for {profile_id}."
            )

            return experience, education

        except Exception:

            logger.exception(
                f"Failed to capture history for profile {profile_id}"
            )

            return None, None

    def capture_profile(self, profile_id, profile_url):

        """
        Existing current-data screenshot workflow.
        Kept compatible with the existing pipeline.
        """

        try:

            self.open_profile(profile_url)

            top = self.capture_top(profile_id)

            experience = self.capture_experience(
                profile_id,
                profile_url
            )

            logger.info(
                "Profile screenshots captured successfully."
            )

            return top, experience

        except Exception:

            logger.exception(
                f"Failed to capture screenshots for profile {profile_id}"
            )

            return None, None

    def close(self):

        logger.info("Closing browser...")

        if self.context:
            self.context.close()

        if self.playwright:
            self.playwright.stop()

        logger.info("Browser closed.")
