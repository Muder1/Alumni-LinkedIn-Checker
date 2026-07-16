from sheets import get_profiles
from scraper import LinkedInScraper
import time
from pipeline import Pipeline


def main():

    profiles = get_profiles()
    pipeline = Pipeline()

    try:
        profile = profiles[1]

        result = pipeline.process_profile(profile)

        if result is None:

            print("Pipeline Failed")

            return
        
        print("\n==========================")
        print("AI DATA")
        print("==========================")

        for key, value in result["ai_data"].items():
            print(f"{key:15}: {value}")

        print("\n==========================")
        print("CHANGES")
        print("==========================")

        if len(result["changes"]) == 0:

            print("No Changes Found.")

        else:

            for field, values in result["changes"].items():

                print(f"\n{field}")

                print("Old :", values["old"])

                print("New :", values["new"])


            # update_profile(
            #     result["row"],
            #     result["ai_data"],
            #     result["changes"]
            # )

    finally:

        pipeline.close()


if __name__ == "__main__":
    main()