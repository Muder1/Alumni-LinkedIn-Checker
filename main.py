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
    scraper.scroll()
    time.sleep(2)
    scraper.scroll()
    time.sleep(2)
    scraper.capture_experiene(i)
    
scraper.close()