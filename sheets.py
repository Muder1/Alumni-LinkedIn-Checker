import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime

from config import (
    SHEET_NAME,
    CREDENTIALS_FILE,
    COLUMN_MAP,
)
from logger import logger


SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

credentials = Credentials.from_service_account_file(
    CREDENTIALS_FILE,
    scopes=SCOPES,
)

client = gspread.authorize(credentials)

spreadsheet = client.open(SHEET_NAME)
sheet = spreadsheet.worksheet("Sheet2")


def get_profiles():
    """
    Read all alumni profiles from Google Sheet.
    """

    logger.info("Fetching profiles from Google Sheet...")

    records = sheet.get_all_records()

    profiles = []

    for index, record in enumerate(records, start=2):
        record["row"] = index
        profiles.append(record)

    logger.info(f"Loaded {len(profiles)} profiles.")

    return profiles


def update_profile(profile, ai_data, changes):
    """
    Updates only the changed fields in the Google Sheet.
    """

    row = profile["row"]

    logger.info(
        f"Updating Google Sheet for: {profile['Name of the Alumni']}"
    )

    headers = sheet.row_values(1)

    cells = []

    # Update only changed fields
    for sheet_column, ai_key in COLUMN_MAP.items():

        if ai_key not in changes:
            continue

        try:
            col = headers.index(sheet_column) + 1

        except ValueError:

            logger.warning(
                f"Column '{sheet_column}' not found in Google Sheet."
            )
            continue

        cell = sheet.cell(row, col)
        cell.value = ai_data[ai_key]

        cells.append(cell)

        logger.info(
            f"{sheet_column}: "
            f"{changes[ai_key]['old']} -> {changes[ai_key]['new']}"
        )

    today = datetime.now().strftime("%d %b %Y")

    # Last Checked
    if "Last Checked" in headers:

        col = headers.index("Last Checked") + 1

        cell = sheet.cell(row, col)
        cell.value = today

        cells.append(cell)

    # Last Updated
    if changes and "Last Updated" in headers:

        col = headers.index("Last Updated") + 1

        cell = sheet.cell(row, col)
        cell.value = today

        cells.append(cell)

    if cells:

        sheet.update_cells(cells)

        logger.info(
            f"Google Sheet updated successfully for "
            f"{profile['Name of the Alumni']}"
        )

    else:

        logger.info(
            f"No updates required for "
            f"{profile['Name of the Alumni']}"
        )

    return True