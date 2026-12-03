
from dotenv import load_dotenv
import os

import random

MIN_SCAN_DELAY = 1
MAX_SCAN_DELAY = 5

MIN_RETRY_DELAY = 6
MAX_RETRY_DELAY = 10

load_dotenv()

# Browser
PROFILE_PATH = "browser_profile"

# Google Sheets
SHEET_NAME = os.getenv("SHEET_NAME")
SHEET_ID = os.getenv("SHEET_ID")
CREDENTIALS_FILE = os.getenv("GOOGLE_CREDENTIALS")

MAIN_SHEET = "Main"
EDUCATION_SHEET = "Education"
EXPERIENCE_SHEET = "Experience"

# Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
AI_MODEL = "gemini-3.5-flash-lite"

# Processing
BATCH_SIZE = 50
AUTO_UPDATE = True

# Existing current-data column mapping
COLUMN_MAP = {
    "Designation": "job_title",
    "Organization/Institute/University": "company",
    "Sector": "sector",
    "City": "city",
    "State/ Province": "state",
    "Country": "country",
    "Month and Year of Joining": "start_date"
}

# Education columns
EDUCATION_BASE_COLUMNS = [
    "Name",
    "Roll Number"
]

EDUCATION_FIELDS = [
    "Institution",
    "Degree",
    "Field of Study",
    "Start Year",
    "End Year"
]

# Experience columns
EXPERIENCE_BASE_COLUMNS = [
    "Name",
    "Roll Number"
]

EXPERIENCE_FIELDS = [
    "Company",
    "Joining Month",
    "Joining Year",
    "Leaving Month",
    "Leaving Year"
]
