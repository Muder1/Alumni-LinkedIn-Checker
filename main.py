from datetime import datetime
from startup_validation import validate_startup
import time
import random

from config import BATCH_SIZE, AUTO_UPDATE, MIN_SCAN_DELAY, MAX_SCAN_DELAY, MIN_RETRY_DELAY, MAX_RETRY_DELAY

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
            profile_advanced = False

            try:

                logger.info("-" * 80)
                logger.info(
                    f"[{get_next_index() + 1}/{total_profiles}] "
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

                # Skip profiles without LinkedIn URLs
                if linkedin in ("", "0"):

                    skipped += 1

                    logger.warning(
                        "Skipped - No LinkedIn profile."
                    )

                    skip_profile()
                    profile_advanced = True

                    continue

                # Process profile with a maximum of 2 attempts
                result = None

                for attempt in range(1, 3):

                    try:

                        logger.info(
                            f"Pipeline attempt {attempt}/2"
                        )

                        result = pipeline.process_profile(profile)

                        if result is not None:
                            break

                        logger.warning(
                            f"Pipeline returned None "
                            f"on attempt {attempt}/2."
                        )

                    except Exception:

                        logger.exception(
                            f"Pipeline error on attempt {attempt}/2."
                        )

                    if attempt < 2:

                        retry_delay = random.randint(MIN_RETRY_DELAY,MAX_RETRY_DELAY)

                        logger.info(
                            f"Retrying profile in {retry_delay} seconds..."
                        )

                        

                        time.sleep(retry_delay)

                # Both attempts failed
                if result is None:

                    failed += 1

                    logger.error(
                        "Profile failed after 2 attempts. "
                        "Moving to next profile."
                    )

                    mark_profile_completed()
                    profile_advanced = True

                    continue

                # Log extracted AI data
                logger.info("AI DATA")

                for key, value in result["ai_data"].items():
                    logger.info(f"{key:<15}: {value}")

                # Log detected changes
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

                # Update main sheet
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

                # Mark successful completion
                mark_profile_completed()
                profile_advanced = True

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

                if not profile_advanced:

                    mark_profile_completed()
                    profile_advanced = True

            finally:

                time.sleep(random.randint(MIN_SCAN_DELAY,MAX_SCAN_DELAY))

        # Reset index if all profiles have been processed
        reset_if_end(total_profiles)

        # Mark daily quota as completed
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
