from sheets import get_profiles
from scraper import scrape_profile

profiles = get_profiles()

scrape_profile(profiles[1]["Linkedin"])