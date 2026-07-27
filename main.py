from datetime import datetime
from startup_validation import validate_startup
import time
from config import BATCH_SIZE, AUTO_UPDATE
from scheduler import (
    should_run_today,
    get_next_index,
    get_profiles_completed_today,
    mark_profile_completed,
    skip_profile,
    finish_day,
    reset_if_end,
)

from sheets import get_profiles, update_profile
from pipeline import Pipeline
from logger import logger


def main():

    validate_startup()

    if not should_run_today():
        logger.info("Today's quota has already been completed.")
        return

    start_time = datetime.now()

    all_profiles = get_profiles()
    total_profiles = len(all_profiles)

    reset_if_end(total_profiles)

    pipeline = Pipeline()

    updated = 0
    unchanged = 0
    failed = 0
    skipped = 0

    logger.info("=" * 80)
    logger.info("Starting LinkedIn Alumni Scan")
    logger.info(f"Profiles Found      : {total_profiles}")
    logger.info(f"Starting Profile    : {get_next_index() + 1}")
    logger.info(
        f"Completed Today     : "
        f"{get_profiles_completed_today()}/{BATCH_SIZE}"
    )
    logger.info(f"Auto Update         : {AUTO_UPDATE}")
    logger.info("=" * 80)

    try:

        while (
            should_run_today()
            and get_next_index() < total_profiles
        ):

            profile = all_profiles[get_next_index()]

            try:

                logger.info("-" * 80)
                logger.info(
                    f"[{get_next_index()+1}/{total_profiles}] "
                    "Processing Profile"
                )

                logger.info(
                    f"Name      : {profile['Name of the Alumni']}"
                )

                logger.info(
                    f"Roll No   : {profile['Roll No']}"
                )

                logger.info(
                    f"LinkedIn  : {profile['Linkedin']}"
                )

                logger.info("-" * 80)

                linkedin = str(profile["Linkedin"]).strip()

                if linkedin in ("", "0"):

                    skipped += 1

                    logger.warning(
                        "Skipped - No LinkedIn profile."
                    )

                    skip_profile()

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

                        logger.info(field)
                        logger.info(
                            f"    Old : {values['old']}"
                        )
                        logger.info(
                            f"    New : {values['new']}"
                        )

                if AUTO_UPDATE:

                    update_profile(
                        profile,
                        result["ai_data"],
                        result["changes"],
                    )

                    if result["changes"]:
                        logger.info(
                            "Google Sheet updated."
                        )
                    else:
                        logger.info(
                            "Last Checked updated."
                        )

                else:

                    logger.info(
                        "Auto Update Disabled."
                    )

                mark_profile_completed()

                logger.info(
                    f"Completed Today : "
                    f"{get_profiles_completed_today()}/{BATCH_SIZE}"
                )

            except Exception:

                failed += 1

                logger.exception(
                    f"Failed processing "
                    f"{profile['Name of the Alumni']}"
                )

            finally:

                time.sleep(5)

        reset_if_end(total_profiles)

        if get_profiles_completed_today() >= BATCH_SIZE:

            finish_day()

            logger.info(
                "Today's quota completed."
            )

    finally:

        pipeline.close()

    elapsed = datetime.now() - start_time

    logger.info("=" * 80)
    logger.info("SCAN SUMMARY")
    logger.info("=" * 80)
    logger.info(
        f"Completed Today : "
        f"{get_profiles_completed_today()}/{BATCH_SIZE}"
    )
    logger.info(f"Updated         : {updated}")
    logger.info(f"No Changes      : {unchanged}")
    logger.info(f"Skipped         : {skipped}")
    logger.info(f"Failed          : {failed}")
    logger.info(
        f"Next Profile    : {get_next_index() + 1}"
    )
    logger.info(f"Execution Time  : {elapsed}")
    logger.info("=" * 80)


if __name__ == "__main__":
    main()