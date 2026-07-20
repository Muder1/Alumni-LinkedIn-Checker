from datetime import datetime
import time

from sheets import get_profiles, update_profile
from pipeline import Pipeline
from config import AUTO_UPDATE
from logger import logger


def main():

    start_time = datetime.now()

    profiles = get_profiles()
    pipeline = Pipeline()

    total = len(profiles)

    updated = 0
    unchanged = 0
    failed = 0
    skipped = 0

    logger.info("=" * 80)
    logger.info("Starting LinkedIn Alumni Scan")
    logger.info(f"Profiles Found : {total}")
    logger.info(f"Auto Update    : {AUTO_UPDATE}")
    logger.info("=" * 80)

    try:

        for i, profile in enumerate(profiles, start=1):

            try:

                logger.info("-" * 80)
                logger.info(f"[{i}/{total}] Processing Profile")
                logger.info(f"Name      : {profile['Name of the Alumni']}")
                logger.info(f"Roll No   : {profile['Roll No']}")
                logger.info(f"LinkedIn  : {profile['Linkedin']}")
                logger.info("-" * 80)

                linkedin = str(profile["Linkedin"]).strip()

                if linkedin == "0":

                    skipped += 1
                    logger.warning("Skipped - No LinkedIn profile.")
                    continue

                result = pipeline.process_profile(profile)

                if result is None:

                    failed += 1
                    logger.error("Pipeline failed.")
                    continue

                logger.info("AI DATA")

                for key, value in result["ai_data"].items():
                    logger.info(f"{key:<15}: {value}")


                logger.info("CHANGES")

                if not result["changes"]:

                    unchanged += 1
                    logger.info("No changes detected.")

                else:

                    updated += 1

                    for field, values in result["changes"].items():

                        logger.info(f"{field}")
                        logger.info(f"    Old : {values['old']}")
                        logger.info(f"    New : {values['new']}")

                if AUTO_UPDATE:

                    update_profile(
                        profile,
                        result["ai_data"],
                        result["changes"]
                    )

                    if result["changes"]:
                        logger.info("Google Sheet updated (changes + Last Checked).")
                    else:
                        logger.info("Last Checked updated.")

                else:

                    logger.info("Auto Update Disabled.")

            except Exception:

                failed += 1

                logger.exception(
                    f"Failed processing {profile['Name of the Alumni']}"
                )

            finally:

                time.sleep(5)

    finally:

        pipeline.close()

    elapsed = datetime.now() - start_time

    logger.info("=" * 80)
    logger.info("SCAN SUMMARY")
    logger.info("=" * 80)
    logger.info(f"Profiles Scanned : {total}")
    logger.info(f"Updated          : {updated}")
    logger.info(f"No Changes       : {unchanged}")
    logger.info(f"Skipped          : {skipped}")
    logger.info(f"Failed           : {failed}")
    logger.info(f"Execution Time   : {elapsed}")
    logger.info("=" * 80)


if __name__ == "__main__":
    main()