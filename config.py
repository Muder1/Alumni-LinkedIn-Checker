from dotenv import load_dotenv
import os

load_dotenv()

SHEET_NAME = os.getenv("SHEET_NAME")
SHEET_ID = os.getenv("SHEET_ID")
CREDENTIALS_FILE = os.getenv("GOOGLE_CREDENTIALS")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
AI_MODEL = "gemini-3.1-flash-lite"
COLUMN_MAP = {
    "Designation": "job_title",
    "Organization/Institute/University": "company",
    "Sector": "sector",
    "City": "city",
    "State/ Province": "state",
    "Country": "country",
    "Month and Year of Joining": "start_date"
}
COLUMN_MAP = {
    "Designation": "job_title",
    "Organization/Institute/University": "company",
    "Sector": "sector",
    "City": "city",
    "State/ Province": "state",
    "Country": "country",
    "Month and Year of Joining": "start_date"
}
AUTO_UPDATE = True