
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime

from config import (
    SHEET_NAME,
    CREDENTIALS_FILE,
    COLUMN_MAP,
    MAIN_SHEET,
    EDUCATION_SHEET,
    EXPERIENCE_SHEET,
    EDUCATION_BASE_COLUMNS,
    EDUCATION_FIELDS,
    EXPERIENCE_BASE_COLUMNS,
    EXPERIENCE_FIELDS
)

from logger import logger


# ==========================================
# GOOGLE SHEETS CONNECTION
# ==========================================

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

# Main alumni sheet
sheet = spreadsheet.worksheet(MAIN_SHEET)

# History sheets
education_sheet = spreadsheet.worksheet(EDUCATION_SHEET)
experience_sheet = spreadsheet.worksheet(EXPERIENCE_SHEET)


# ==========================================
# FETCH ALUMNI PROFILES
# ==========================================

def get_profiles():
    """
    Read all alumni profiles from the main sheet.
    """

    logger.info("Fetching profiles from main sheet...")

    records = sheet.get_all_records()

    profiles = []

    for index, record in enumerate(records, start=2):
        record["row"] = index
        profiles.append(record)

    logger.info(f"Loaded {len(profiles)} profiles.")

    return profiles


# ==========================================
# UPDATE CURRENT ALUMNI DATA
# ==========================================

def update_profile(profile, ai_data, changes):
    """
    Update only the changed fields in the main sheet.
    """

    row = profile["row"]

    logger.info(
        f"Updating main sheet for: {profile['Name of the Alumni']}"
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
                f"Column '{sheet_column}' not found in main sheet."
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
            f"Main sheet updated successfully for "
            f"{profile['Name of the Alumni']}"
        )

    else:

        logger.info(
            f"No updates required for "
            f"{profile['Name of the Alumni']}"
        )

    return True


# ==========================================
# COLUMN NUMBER TO EXCEL LETTER
# ==========================================

def get_column_letter(column_number):
    """
    Convert a 1-based column number to an Excel column letter.
    """

    result = ""

    while column_number:

        column_number, remainder = divmod(
            column_number - 1,
            26
        )

        result = chr(65 + remainder) + result

    return result


# ==========================================
# UPDATE HORIZONTAL HISTORY SHEET
# ==========================================

def update_horizontal_history(
    worksheet,
    profile,
    records,
    base_columns,
    fields,
    field_mapping
):
    """
    Store all records for one alumnus in a single row.

    Each experience or education entry occupies
    a separate numbered group of columns.

    Existing records are replaced using Roll Number.
    """

    # Do not modify existing records if extraction failed
    if records is None:

        logger.error(
            f"Extraction failed for {profile['Name of the Alumni']}. "
            f"Existing {worksheet.title} records preserved."
        )

        return False

    if not isinstance(records, list):

        logger.error(
            f"Invalid extraction format for {worksheet.title}."
        )

        return False

    name = str(profile["Name of the Alumni"]).strip()
    roll_no = str(profile["Roll No"]).strip()

    if not roll_no:

        logger.error(
            f"Missing Roll Number for {name}. "
            f"Cannot update {worksheet.title}."
        )

        return False

    logger.info(
        f"Updating {worksheet.title} for {name} ({roll_no})"
    )

    # --------------------------------------
    # Generate required headers
    # --------------------------------------

    required_headers = list(base_columns)

    for index in range(1, len(records) + 1):

        for field in fields:

            required_headers.append(
                f"{field} {index}"
            )

    # Read existing headers
    existing_headers = worksheet.row_values(1)

    # Preserve existing columns
    headers = list(existing_headers)

    # Add any missing columns
    for header in required_headers:

        if header not in headers:
            headers.append(header)

    # --------------------------------------
    # Ensure sufficient worksheet columns
    # --------------------------------------

    if len(headers) > worksheet.col_count:

        worksheet.add_cols(
            len(headers) - worksheet.col_count
        )

    # Write updated headers
    worksheet.update(
        range_name=f"A1:{get_column_letter(len(headers))}1",
        values=[headers]
    )

    # --------------------------------------
    # Find alumnus using Roll Number
    # --------------------------------------

    all_values = worksheet.get_all_values()

    roll_col = headers.index("Roll Number")

    target_row = None

    for row_index, row in enumerate(
        all_values[1:],
        start=2
    ):

        if (
            len(row) > roll_col
            and str(row[roll_col]).strip() == roll_no
        ):

            target_row = row_index
            break

    # If alumnus does not exist, use a new row
    if target_row is None:

        target_row = len(all_values) + 1

    # --------------------------------------
    # Prepare a fresh row
    # --------------------------------------

    row_data = [""] * len(headers)

    row_data[headers.index("Name")] = name
    row_data[headers.index("Roll Number")] = roll_no

    # --------------------------------------
    # Populate numbered record groups
    # --------------------------------------

    for index, record in enumerate(
        records,
        start=1
    ):

        if not isinstance(record, dict):
            continue

        for field in fields:

            ai_key = field_mapping[field]

            value = record.get(ai_key, "") or ""

            header = f"{field} {index}"

            column_index = headers.index(header)

            row_data[column_index] = value

    # --------------------------------------
    # Write complete alumnus row
    # --------------------------------------

    worksheet.update(
        range_name=(
            f"A{target_row}:"
            f"{get_column_letter(len(headers))}{target_row}"
        ),
        values=[row_data]
    )

    logger.info(
        f"{worksheet.title} updated successfully for {name}. "
        f"Records extracted: {len(records)}."
    )

    return True


# ==========================================
# UPDATE EXPERIENCE SHEET
# ==========================================

def update_experience(profile, experiences):
    """
    Store all professional experiences in one row.
    """

    field_mapping = {

        "Company": "company_name",

        "Joining Month": "joining_month",

        "Joining Year": "joining_year",

        "Leaving Month": "leaving_month",

        "Leaving Year": "leaving_year"
    }

    return update_horizontal_history(
        worksheet=experience_sheet,
        profile=profile,
        records=experiences,
        base_columns=EXPERIENCE_BASE_COLUMNS,
        fields=EXPERIENCE_FIELDS,
        field_mapping=field_mapping
    )


# ==========================================
# UPDATE EDUCATION SHEET
# ==========================================

def update_education(profile, education):
    """
    Store all education entries in one row.
    """

    field_mapping = {

        "Institution": "institution",

        "Degree": "degree",

        "Field of Study": "field_of_study",

        "Start Year": "start_year",

        "End Year": "end_year"
    }

    return update_horizontal_history(
        worksheet=education_sheet,
        profile=profile,
        records=education,
        base_columns=EDUCATION_BASE_COLUMNS,
        fields=EDUCATION_FIELDS,
        field_mapping=field_mapping
    )
