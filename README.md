# LinkedIn Alumni Monitor

An automated LinkedIn profile monitoring system that periodically scans LinkedIn profiles, extracts the latest professional information using Google's Gemini Vision model, detects changes, and updates a Google Sheet automatically.

Designed for universities, alumni offices, placement cells, and organizations that maintain large alumni databases.

---

## Features

- 🔍 Automated LinkedIn profile monitoring
- 🤖 AI-powered information extraction using Gemini Vision
- 📄 Google Sheets integration
- 🔄 Automatic change detection
- 📸 Screenshot-based extraction for improved reliability
- 💾 Persistent browser session (login only once)
- 📅 Daily batch processing
- ♻ Resume from interruptions
- 📝 Comprehensive logging
- 🔁 Automatic retries for Gemini extraction
- ✅ Startup validation
- ⚙ Configurable through `.env` and `config.py`

---

# Information Extracted

The monitor tracks the following information:

- Current Organization
- Job Title
- Sector
- City
- State / Province
- Country
- Month & Year of Joining

Whenever a change is detected, the corresponding Google Sheet is automatically updated.

---

# Project Structure

```text
.
├── AI/                         # Gemini prompts and extraction
├── browser_profile/            # Persistent Chrome profile
├── logs/                       # Daily logs & AI outputs
├── screenshots/                # Captured screenshots
│
├── comparator.py
├── config.py
├── extractor.py
├── login.py
├── logger.py
├── main.py
├── pipeline.py
├── scheduler.py
├── scraper.py
├── sheets.py
├── setup_scheduler.py
├── remove_scheduler.py
├── startup_validation.py
│
├── requirements.txt
├── README.md
└── .env.example
```

---

# Requirements

- Python 3.10+
- Google Chrome
- LinkedIn Account
- Gemini API Key
- Google Cloud Service Account

---

# Installation

Clone the repository.

```bash
git clone https://github.com/<username>/linkedin-alumni-monitor.git

cd linkedin-alumni-monitor
```

Install the required dependencies.

```bash
pip install -r requirements.txt
```

---

# Configuration

## 1. Environment Variables

Create a `.env` file in the project root.

Example:

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
SHEET_NAME=YOUR_SHEET_NAME
GOOGLE_CREDENTIALS=credentials.json
SHEET_ID=YOUR_SHEET_ID
```

---

## 2. Google Service Account

Create a Google Cloud Service Account and download the credentials JSON.

Place it in the project root.

```text
credentials.json
```

Share your Google Sheet with the Service Account email.

---

## 3. Configure the Project

Update any project-specific settings inside `config.py`, such as:

- Google Sheet Name
- Batch Size
- Retry Limits
- Timeouts
- Browser Settings

---

# First-Time Login

Run:

```bash
python login.py
```

This will:

- Launch Chrome
- Allow you to log into LinkedIn
- Save your browser session

This is required **only once**.

---

# Running the Monitor

After completing the login step, simply run:

```bash
python main.py
```

The monitor will automatically:

- Validate the project setup
- Resume from the previous state
- Scan the configured batch of profiles
- Capture screenshots
- Extract information using Gemini Vision
- Compare with existing records
- Update Google Sheets
- Save logs
- Exit when finished

---

# Automatic Startup (Optional)

To automatically start the monitor whenever you log into Windows:

```bash
python setup_scheduler.py
```

The scheduler creates a Windows Task Scheduler entry.

Since the monitor tracks its progress internally, it safely exits if the daily quota has already been completed.

---

# Logging

Logs are stored inside:

```text
logs/
```

Each run records:

- Startup validation
- Processing status
- AI extraction results
- Detected changes
- Errors
- Runtime statistics

---

# Screenshots

Screenshots captured during scraping are stored in:

```text
screenshots/
```

Both the profile overview and Experience section are archived for debugging purposes.

---

# Startup Validation

Before processing begins, the application checks for:

- `.env`
- `credentials.json`
- Browser profile
- Required project directories

If any required resource is missing, the application exits with a descriptive error message.

---

# State Management

The monitor maintains its progress using a persistent state file.

It keeps track of:

- Last processed profile
- Profiles processed today
- Last completed run

This allows the application to resume exactly where it stopped, even after an unexpected shutdown or system restart.

---

# Technologies Used

- Python
- Playwright
- Google Gemini Vision
- Google Sheets API
- gspread
- Pillow
- python-dotenv

---

# Use Cases

- University Alumni Offices
- Placement Cells
- Professional Associations
- Corporate Alumni Networks
- Community Member Tracking

---

# Security

The following files should **never** be committed to Git:

```text
.env
credentials.json
browser_profile/
logs/
screenshots/
state.json
__pycache__/
```


---

# Disclaimer

This project is intended for maintaining alumni records using publicly accessible LinkedIn profile information.

Users are responsible for ensuring that their usage complies with LinkedIn's Terms of Service and all applicable privacy and data protection regulations.


---

## Author

Developed by **Muder Batterywala**  
B.Tech Electrical Engineering, IIT Gandhinagar