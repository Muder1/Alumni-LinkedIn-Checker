from scraper import LinkedInScraper
from AI.extractor import extract_profile
from comparator import compare
import traceback
import time


class Pipeline:

    def __init__(self):

        self.scraper = LinkedInScraper()
        self.scraper.start()

    def process_profile(self, profile):

        print(f"\nProcessing : {profile['Name of the Alumni']}")

        try:

            if "?" in profile["Linkedin"]:
                linkedin_id = profile["Linkedin"].split("?")[0]
            else:
                linkedin_id = profile["Linkedin"]

            top_image, experience_image = self.scraper.capture_profile(
                profile["Roll No"],
                linkedin_id
            )

            ai_data = None

            for attempt in range(3):
                try:
                    ai_data = extract_profile(top_image, experience_image)

                    if ai_data is not None:
                        break

                    print(f"Gemini returned no data. Retrying ({attempt + 1}/3)...")

                except Exception as e:
                    print(f"Gemini attempt {attempt + 1}/3 failed: {e}")

                if attempt < 2:
                    time.sleep(5)

            if ai_data is None:
                print("Gemini failed after 3 attempts.")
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

            return {
                "row": profile["row"],
                "roll_no": profile["Roll No"],
                "changes": changes,
                "ai_data": ai_data
            }

        except Exception:

            traceback.print_exc()
            return None

    def close(self):

        self.scraper.close()