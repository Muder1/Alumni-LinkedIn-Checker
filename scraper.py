from playwright.sync_api import sync_playwright, TimeoutError
from pathlib import Path
import os
import time

PROFILE_PATH = "browser_profile"

Path("screenshots/top").mkdir(parents=True, exist_ok=True)
Path("screenshots/experience").mkdir(parents=True, exist_ok=True)

class LinkedInScraper:

    def __init__(self):

        self.playwright = None
        self.context = None
        self.page = None
    
    def start(self):

        self.playwright = sync_playwright().start()

        self.context = self.playwright.chromium.launch_persistent_context(
            PROFILE_PATH,
            channel = "chrome",
            headless = False,
            viewport = {"width":1440,"height":900}
        )

        self.page = self.context.new_page()
        print("Chrome Started")
    
    def open_profile(self,url):

        print(f"Opening : {url}")

        self.page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=60000
        )

        self.page.wait_for_timeout(3000)
    
    def capture_top(self,profile_id):

        filename = f"screenshots/top/{profile_id}.png"

        self.page.screenshot(
            path = filename
        )

        print("Top Screenshot Saved")

        return filename
        

    def capture_experience(self, profile_id, profile_url):

        experience_url = profile_url.rstrip("/") + "/details/experience/"

        self.page.goto(
            experience_url,
            wait_until="domcontentloaded",
            timeout=60000
        )

        self.page.wait_for_timeout(3000)

        filename = f"screenshots/experience/{profile_id}.png"

        self.page.screenshot(
            path=f"screenshots/experience/{profile_id}.png"
        )

        print("Experience Screenshot Saved")

        return filename

    def close(self):

        self.context.close()
        self.playwright.stop()

        print("Browser Closed")
    
    def capture_profile(self, profile_id, profile_url):

        try:
            
            self.open_profile(profile_url)

            top = self.capture_top(profile_id)

            experience = self.capture_experience(profile_id, profile_url)

            return top, experience
        
        except Exception as e:
            print(e)
            return None, None