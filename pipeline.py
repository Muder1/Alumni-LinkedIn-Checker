from scraper import LinkedInScraper
from AI.extractor import extract_profile
from comparator import compare
from logger import logger

import time


class Pipeline:

    def __init__(self):

        self.scraper = LinkedInScraper()
        self.scraper.start()

    def process_profile(self, profile):

        logger.info(
            f"Starting pipeline for: {profile['Name of the Alumni']}"
        )

        try:

            linkedin_id = str(profile["Linkedin"]).split("?")[0].strip()

            logger.info("Capturing LinkedIn screenshots...")

            top_image, experience_image = self.scraper.capture_profile(
                profile["Roll No"],
                linkedin_id
            )

            if top_image is None or experience_image is None:

                logger.error("Failed to capture screenshots.")

                return None

            logger.info("Running AI extraction...")

            ai_data = None

            for attempt in range(3):

                logger.info(f"Gemini Attempt {attempt + 1}/3")

                try:

                    ai_data = extract_profile(
                        top_image,
                        experience_image
                    )

                    if ai_data is not None:

                        logger.info("AI extraction successful.")

                        break

                    logger.warning(
                        f"Gemini returned no data (Attempt {attempt + 1}/3)"
                    )

                except Exception:

                    logger.exception(
                        f"Gemini attempt {attempt + 1}/3 failed."
                    )

                if attempt < 2:
                    time.sleep(5)

            if ai_data is None:

                logger.error("Gemini failed after 3 attempts.")

                return None

            logger.info("Comparing AI data with Google Sheet...")

            sheet_data = {

                "company": profile["Organization/Institute/University"],

                "job_title": profile["Designation"],

                "sector": profile["Sector"],

                "city": profile["City"],

                "state": profile["State/ Province"],

                "country": profile["Country"],

                "start_date": profile["Month and Year of Joining"]

            }

            changes = compare(sheet_data, ai_data)

            logger.info(
                f"Comparison complete. {len(changes)} field(s) changed."
            )

            return {

                "row": profile["row"],

                "roll_no": profile["Roll No"],

                "changes": changes,

                "ai_data": ai_data

            }

        except Exception:

            logger.exception(
                f"Pipeline failed for {profile['Name of the Alumni']}"
            )

            return None

    def close(self):

        logger.info("Shutting down pipeline...")

        self.scraper.close()

        logger.info("Pipeline shutdown complete.")