from sheets import get_profiles
from scraper import LinkedInScraper
import time

profiles = get_profiles()

scraper = LinkedInScraper()

scraper.start()


for i in range(1,6):
    scan = profiles[i]
    scraper.open_profile(scan["Linkedin"])
    scraper.capture_top(i)
    time.sleep(5)
    scraper.capture_experience(i,scan["Linkedin"])
    time.sleep(2)
    
scraper.close()