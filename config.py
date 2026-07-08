from dotenv import load_dotenv
import os

load_dotenv()

SHEET_NAME = os.getenv("SHEET_NAME")
SHEET_ID = os.getenv("SHEET_ID")
CREDENTIALS_FILE = os.getenv("GOOGLE_CREDENTIALS")