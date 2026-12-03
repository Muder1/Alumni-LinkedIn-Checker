# LinkedIn Alumni Monitor

An automated LinkedIn profile monitoring system that periodically scans alumni profiles, extracts professional information using Google's Gemini Vision model, detects changes, and updates Google Sheets.

Designed for university alumni offices, placement cells, professional associations, and organizations that maintain alumni databases.

> **Important:** Use this project only in ways permitted by LinkedIn's Terms of Service and applicable privacy and data-protection laws. Keep scan volumes conservative, respect platform limits, and stop if LinkedIn presents a security check, CAPTCHA, or verification challenge.

---

## Features

- Automated monitoring of LinkedIn profiles
- AI-powered extraction using Google Gemini Vision
- Google Sheets integration
- Change detection against existing records
- Screenshot-based extraction
- Persistent Chrome session, so login is not required for every run
- Daily batch processing with progress tracking
- Resume processing after interruptions or restarts
- Separate tracking of current profile information, work experience, and education
- Automatic retries for failed processing and AI extraction
- Startup validation for required files and directories
- Daily logs and saved screenshots for troubleshooting
- Configuration through `.env` and `config.py`

---

## Information Tracked

### Current profile information

The monitor extracts and checks:

- Current organization
- Job title / designation
- Sector
- City
- State / Province
- Country
- Month and year of joining

When a change is detected, the relevant fields in the main Google Sheet can be updated.

### Work experience

The experience tracker stores multiple work-experience records for each alumnus, including:

- Company / organization
- Joining month and year
- Leaving month and year

Internships are excluded from the experience records.

### Education

The education tracker stores multiple higher-education records for each alumnus, including:

- Institution
- Degree
- Field of study
- Start year
- End year

School education and certifications are excluded.

---

## Google Sheets Structure

The project uses three worksheets:

| Worksheet | Purpose |
|---|---|
| `main` | Alumni identity and current professional information |
| `experience` | Work-experience records, with one alumnus per row |
| `education` | Education records, with one alumnus per row |

The alumnus's **Roll Number** is used as the unique identifier to match records across worksheets. Names and roll numbers are taken from the main worksheet.

Make sure the worksheet names and column headers in your Google Sheet match the configuration and the format expected by the project.

---

## Project Structure

```text
.
├── AI/
│   ├── prompts.py                 # Gemini extraction prompts
│   └── extractor.py               # AI extraction and response handling
├── browser_profile/               # Persistent Chrome profile (created at runtime)
├── logs/                          # Logs and saved AI outputs
├── screenshots/
│   ├── top/                       # Profile overview screenshots
│   ├── experience/                # Experience-section screenshots
│   └── education/                 # Education-section screenshots
├── comparator.py                  # Compares extracted and existing data
├── config.py                      # Project configuration
├── login.py                       # First-time LinkedIn login
├── logger.py                      # Logging setup
├── main.py                        # Main execution entry point
├── pipeline.py                    # Profile-processing pipeline
├── scheduler.py                   # Scheduling and progress state
├── scraper.py                     # Playwright browser and screenshot capture
├── sheets.py                      # Google Sheets operations
├── setup_scheduler.py             # Windows Task Scheduler setup
├── remove_scheduler.py            # Removes the scheduled task
├── startup_validation.py           # Checks required setup before execution
├── requirements.txt
├── README.md
└── .env.example
```

Some folders and state files are created automatically when the project runs.

---

## Requirements

- Windows (the provided scheduler setup uses Windows Task Scheduler)
- Python 3.10 or later
- Google Chrome installed
- A LinkedIn account
- A Gemini API key
- A Google Cloud service account with access to the target Google Sheet

Use the same Python version across development and deployment where possible. The dependency versions in `requirements.txt` should be installed in a virtual environment.

---

## Installation

### 1. Clone the repository

```powershell
git clone https://github.com/<username>/linkedin-alumni-monitor.git
cd linkedin-alumni-monitor
```

### 2. Create and activate a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use an appropriately configured PowerShell execution policy or activate the environment using Command Prompt:

```bat
venv\Scripts\activate.bat
```

### 3. Install Python dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Install Playwright browser dependencies

```powershell
playwright install chromium
```

The current browser configuration uses `channel="chrome"`, so **Google Chrome must also be installed on the computer**. Installing Playwright's bundled Chromium does not install Google Chrome.

---

## Configuration

### 1. Environment variables

Create a `.env` file in the project root. Use `.env.example` as a reference.

Example:

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
SHEET_NAME=YOUR_SHEET_NAME
GOOGLE_CREDENTIALS=credentials.json
SHEET_ID=YOUR_SHEET_ID
```

Use the exact variable names expected by `config.py`. Do not commit your actual `.env` file.

### 2. Google service account

1. Create a service account in Google Cloud.
2. Enable the Google Sheets API for the project.
3. Download the service-account JSON key.
4. Place the JSON file in the project root, using the filename configured in `.env` (for example, `credentials.json`).
5. Share the target Google Sheet with the service account's email address and grant it the required access.

Keep the credentials JSON private. Do not upload it to a public repository.

### 3. Project configuration

Review `config.py` and update project-specific settings, including:

- Google Sheets and worksheet configuration
- Batch size and daily processing limits
- Retry limits and delays
- Browser and timeout settings
- File and directory paths
- Automatic Google Sheets update settings

The values in `config.py` determine how the monitor behaves. Check them before running the project on a new computer.

---

## First-Time LinkedIn Login

Run:

```powershell
python login.py
```

This should launch Google Chrome using the project's persistent browser profile. Log in to LinkedIn manually in the opened browser. Once the login session is saved, the monitor can reuse it on later runs.

This is normally required once per computer or browser-profile setup. If the `browser_profile/` directory is deleted or the session expires, you may need to log in again.

If Chrome does not open, check that:

- Google Chrome is installed.
- The virtual environment is activated and dependencies are installed.
- `login.py` is being run from the project root.
- The script's entry-point code invokes the login function.

---

## Running the Monitor

After completing the login and configuration steps, run:

```powershell
python main.py
```

The monitor will:

1. Validate the project setup.
2. Load its saved progress.
3. Read the configured batch of alumni profiles.
4. Open each profile using the persistent Chrome session.
5. Capture the relevant profile, experience, and education screenshots.
6. Send the screenshots to Gemini for structured extraction.
7. Compare the extracted information with existing records.
8. Update the configured Google Sheets worksheets when automatic updates are enabled.
9. Save logs and processing progress.
10. Stop when the configured daily processing limit is reached or the batch is complete.

A failed profile is retried according to the retry settings. If processing still fails, the monitor records the failure and advances rather than remaining stuck on the same profile indefinitely.

---

## Progress and Resume Behaviour

The monitor maintains a persistent state file to keep track of processing progress, including:

- The last processed profile
- The number of profiles processed for the day
- The last completed run

This allows processing to resume after an interruption or system restart.

Keep the state file between runs. Deleting it may reset the saved progress and cause profiles to be processed again.

---

## Automatic Startup (Optional)

The project includes scripts to register or remove a Windows Task Scheduler task.

To configure automatic startup:

```powershell
python setup_scheduler.py
```

To remove the scheduled task:

```powershell
python remove_scheduler.py
```

Review the task's trigger, working directory, Python interpreter, and environment before relying on scheduled execution. The computer must be available and the required project files and credentials must remain accessible.

---

## Logs and Screenshots

### Logs

Logs are stored in:

```text
logs/
```

They can contain startup validation results, processing status, extraction output, detected changes, errors, and runtime information.

### Screenshots

Screenshots are stored under:

```text
screenshots/
├── top/
├── experience/
└── education/
```

These files are useful for checking what information was visible to the extractor and troubleshooting extraction issues. They may contain personal information; protect them accordingly and remove them when no longer needed.

---

## Troubleshooting

### Chrome does not open

- Confirm Google Chrome is installed.
- Activate the project's virtual environment.
- Install dependencies with `pip install -r requirements.txt`.
- Run `playwright install chromium`.
- Run commands from the project root and check the terminal output.

### LinkedIn login is not retained

- Confirm that the `browser_profile/` directory is being created and retained.
- Do not run multiple instances of the monitor against the same browser profile.
- If the session has expired, run `python login.py` and log in again.

### Google Sheets access fails

- Check `SHEET_ID`, `SHEET_NAME`, and `GOOGLE_CREDENTIALS` in `.env`.
- Confirm the credentials JSON exists at the configured path.
- Confirm the service-account email has been granted access to the spreadsheet.
- Confirm the Google Sheets API is enabled in Google Cloud.

### Gemini extraction fails

- Check that `GEMINI_API_KEY` is valid and available.
- Check network connectivity and API quota.
- Review the logs and saved screenshots to identify whether the issue is with profile capture or extraction.

### LinkedIn displays a warning or verification challenge

Stop automated processing and review the notice. Do not attempt to bypass CAPTCHA, verification, or other security controls. Resume only when it is appropriate and permitted to do so.

---

## Technologies Used

- Python
- Playwright
- Google Gemini (`google-genai`)
- Google Sheets API
- gspread
- Pillow
- Pydantic
- python-dotenv

---

## Use Cases

- University alumni offices
- Placement and career-development cells
- Professional associations
- Corporate alumni networks
- Organizations maintaining professional member records

---

## Security and Privacy

Do not commit the following files or directories to Git:

```text
.env
credentials.json
browser_profile/
logs/
screenshots/
state.json
venv/
__pycache__/
```

Also ensure that:

- API keys and service-account credentials are kept private.
- Access to the Google Sheet is limited to authorized users.
- Screenshots and logs are stored securely because they may contain personal data.
- Alumni data is collected, processed, retained, and shared only with an appropriate lawful basis and authorization.

---

## Disclaimer

This project is intended to support alumni-record maintenance. Users are responsible for ensuring that their use of LinkedIn, the Google Sheets API, and any personal data complies with the relevant platform terms, privacy requirements, and applicable laws. This project does not guarantee uninterrupted access to LinkedIn or successful extraction from every profile.

---

## Author

**Muder Batterywala**  
B.Tech, Electrical Engineering  
Indian Institute of Technology Gandhinagar
