from playwright.sync_api import sync_playwright
from config import PROFILE_PATH

def create_session():
    with sync_playwright() as p:

        context = p.chromium.launch_persistent_context(
            PROFILE_PATH,
            headless=False,
            channel="chrome"      # Uses installed Google Chrome
        )

        page = context.new_page()

        page.goto("https://www.linkedin.com/login")

        print("\nLog into LinkedIn manually.")
        print("After you reach your LinkedIn home page, press ENTER here.\n")

        input()

        context.close()
        
create_session()