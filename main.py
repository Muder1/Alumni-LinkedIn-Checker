from sheets import get_profiles, update_profile
import time
from pipeline import Pipeline
from config import AUTO_UPDATE


def main():

    profiles = get_profiles()
    pipeline = Pipeline()
    total = len(profiles)
    updated = 0
    unchanged = 0
    failed = 0
    skipped = 0

    try:

        for i, profile in enumerate(profiles, start=1):

            try:
                print(f"\n[{i}/{total}] {profile['Name of the Alumni']}")
                linkedin = str(profile["Linkedin"]).strip()

                if linkedin == "0":
                    skipped += 1
                    print("No LinkedIn profile.")
                    continue

                result = pipeline.process_profile(profile)

                if result is None:
                    failed += 1
                    print("Pipeline Failed")
                    continue
            
                print("\n==========================")
                print("AI DATA")
                print("==========================")

                for key, value in result["ai_data"].items():
                    print(f"{key:15}: {value}")

                print("\n==========================")
                print("CHANGES")
                print("==========================")

                if not result["changes"]:

                    unchanged += 1
                    print("No Changes Found.")

                else:

                    updated += 1

                    for field, values in result["changes"].items():

                        print(f"\n{field}")

                        print("Old :", values["old"])

                        print("New :", values["new"])
                    
                    if AUTO_UPDATE:
                        update_profile(profile, result["ai_data"],result["changes"])
                    else:
                        print("Auto Update Disabled")
                
            except Exception as e:
                failed += 1
                print(f"Error processing {profile['Name of the Alumni']}: {e}")

            finally:
                time.sleep(5)

    finally:
        pipeline.close()

    print("\n" + "=" * 40)
    print("SCAN SUMMARY")
    print("=" * 40)
    print(f"Profiles Scanned : {total}")
    print(f"Updated          : {updated}")
    print(f"No Changes       : {unchanged}")
    print(f"Skipped          : {skipped}")
    print(f"Failed           : {failed}")
    print("=" * 40)


if __name__ == "__main__":
    main()