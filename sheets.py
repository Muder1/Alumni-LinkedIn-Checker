import gspread
from google.oauth2.service_account import Credentials

from config import SHEET_ID, SHEET_NAME, CREDENTIALS_FILE

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

credentials = Credentials.from_service_account_file(
    CREDENTIALS_FILE,
    scopes=SCOPES
)

client = gspread.authorize(credentials)

sheet = client.open(SHEET_NAME).sheet1


def get_profiles():
    
    records =  sheet.get_all_records()
    profiles = []

    for index, record in enumerate(records, start=2):

        record["row"] = index
        profiles.append(record)

    return profiles