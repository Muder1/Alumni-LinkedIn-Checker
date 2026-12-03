
from scraper import LinkedInScraper

from AI.extractor import (
    extract_profile,
    extract_experience,
    extract_education
)

from comparator import compare

from sheets import (
    update_profile,
    update_experience,
    update_education
)

from logger import logger

import time


class Pipeline:

    def __init__(self):

        self.scraper = LinkedInScraper()
        self.scraper.start()

    def retry_extraction(self, extraction_function, image, label):

        """
        Retry Gemini extraction up to 3 times.
        """

        for attempt in range(3):

            logger.info(
                f"{label} Gemini Attempt {attempt + 1}/3"
            )

            try:

                result = extraction_function(image)

                if result is not None:

                    logger.info(
                        f"{label} extraction successful."
                    )

                    return result

                logger.warning(
                    f"{label} extraction returned no data."
                )

            except Exception:

                logger.exception(
                    f"{label} extraction attempt failed."
                )

            if attempt < 2:
                time.sleep(5)

        logger.error(
            f"{label} extraction failed after 3 attempts."
        )

        return None

    def process_profile(self, profile):

        name = profile["Name of the Alumni"]

        logger.info(
            f"Starting pipeline for: {name}"
        )

        try:

            linkedin_id = str(
                profile["Linkedin"]
            ).split("?")[0].strip()

            # ==================================
            # 1. CURRENT PROFILE DATA
            # ==================================

            logger.info("Processing current profile data...")

            top_image, experience_image = (
                self.scraper.capture_profile(
                    profile["Roll No"],
                    linkedin_id
                )
            )

            if top_image is None or experience_image is None:

                logger.error(
                    "Current profile screenshot capture failed."
                )

                return None

            ai_data = None

            for attempt in range(3):

                logger.info(
                    f"Current data Gemini Attempt {attempt + 1}/3"
                )

                try:

                    ai_data = extract_profile(
                        top_image,
                        experience_image
                    )

                    if ai_data is not None:
                        break

                except Exception:

                    logger.exception(
                        "Current data extraction failed."
                    )

                if attempt < 2:
                    time.sleep(5)

            if ai_data is None:

                logger.error(
                    "Current data extraction failed. "
                    "Skipping profile."
                )

                return None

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

            # update_profile(
            #     profile,
            #     ai_data,
            #     changes
            # )

            logger.info(
                f"Current data processing completed for {name}."
            )

            # ==================================
            # 2. EXPERIENCE HISTORY
            # ==================================

            logger.info(
                "Processing complete Experience history..."
            )

            experience_image = self.scraper.capture_experience(
                profile["Roll No"],
                linkedin_id
            )

            if experience_image is not None:

                experiences = self.retry_extraction(
                    extract_experience,
                    experience_image,
                    "Experience"
                )

                if experiences is not None:

                    update_experience(
                        profile,
                        experiences
                    )

                else:

                    logger.error(
                        f"Experience extraction failed for {name}. "
                        "Existing records preserved."
                    )

            else:

                logger.error(
                    f"Experience screenshot failed for {name}."
                )

            # ==================================
            # 3. EDUCATION HISTORY
            # ==================================

            logger.info(
                "Processing complete Education history..."
            )

            education_image = self.scraper.capture_education(
                profile["Roll No"],
                linkedin_id
            )

            if education_image is not None:

                education = self.retry_extraction(
                    extract_education,
                    education_image,
                    "Education"
                )

                if education is not None:

                    update_education(
                        profile,
                        education
                    )

                else:

                    logger.error(
                        f"Education extraction failed for {name}. "
                        "Existing records preserved."
                    )

            else:

                logger.error(
                    f"Education screenshot failed for {name}."
                )

            logger.info(
                f"Pipeline completed for {name}."
            )

            return {

                "row": profile["row"],

                "roll_no": profile["Roll No"],

                "changes": changes,

                "ai_data": ai_data

            }

        except Exception:

            logger.exception(
                f"Pipeline failed for {name}"
            )

            return None

    def close(self):

        logger.info("Shutting down pipeline...")

        self.scraper.close()

        logger.info("Pipeline shutdown complete.")
