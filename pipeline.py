from scraper import LinkedInScraper
from AI.extractor import extract_profile
from comparator import compare
import traceback


class Pipeline:

    def __init__(self):

        self.scraper = LinkedInScraper()
        self.scraper.start()

    def process_profile(self, profile):

        print(f"\nProcessing : {profile['Name of the Alumni']}")

        if str(profile["Linkedin"])!="0":

            try:

                if "?" in profile["Linkedin"]:
                    linkedin_id = profile["Linkedin"].split("?")[0]
                else:
                    linkedin_id = profile["Linkedin"]

                top_image, experience_image = self.scraper.capture_profile(
                    profile["Roll No"],
                    linkedin_id
                )

                ai_data = extract_profile(
                    top_image,
                    experience_image
                )

                if ai_data is None:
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

                changes = compare(
                    sheet_data,
                    ai_data
                )

                return {

                    "row": profile["row"],

                    "roll_no": profile["Roll No"],

                    "changes": changes,

                    "ai_data": ai_data

                }

            except Exception as e:

                traceback.print_exc(e)

                return None

    def close(self):

        self.scraper.close()