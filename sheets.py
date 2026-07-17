import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime


from config import SHEET_ID, SHEET_NAME, CREDENTIALS_FILE, COLUMN_MAP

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

def update_profile(profile, ai_data, changes):
    """
    Updates only the changed fields in the Google Sheet.

    Parameters
    ----------
    profile : dict
        Profile dictionary returned by get_profiles().
        Must contain the 'row' key.

    ai_data : dict
        Output from Gemini.

    changes : dict
        Output from compare().

    Returns
    -------
    bool
        True if sheet updated successfully.
    """

    row = profile["row"]

    # Header row
    headers = sheet.row_values(1)

    cells = []

    # Update only changed fields
    for sheet_column, ai_key in COLUMN_MAP.items():

        if ai_key not in changes:
            continue

        try:
            col = headers.index(sheet_column) + 1
        except ValueError:
            print(f"Column '{sheet_column}' not found.")
            continue

        cell = sheet.cell(row,col)
        cell.value = ai_data[ai_key]

        cells.append(cell)

    today = datetime.now().strftime("%d %b %Y")

    # Last Checked
    if "Last Checked" in headers:

        col = headers.index("Last Checked") + 1

        cell = sheet.cell(row, col)
        cell.value = today

        cells.append(cell)

    # Last Updated (only if changes exist)
    if changes and "Last Updated" in headers:

        col = headers.index("Last Updated") + 1

        cell = sheet.cell(row, col)
        cell.value = today

        cells.append(cell)

    if cells:

        sheet.update_cells(cells)

        print(f"Updated {profile['Name of the Alumni']}")

    else:

        print("No updates required.")

    return True