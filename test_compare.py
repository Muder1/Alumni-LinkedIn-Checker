from comparator import compare

sheet_data = {

    "company": "C-DAC Noida",
    "job_title": "Quantum Application Engineer",
    "location": "Noida, Uttar Pradesh, India",
    "start_date": "Sep 2025"

}

ai_data = {

    "company": "Google",
    "job_title": "Software Engineer",
    "location": "Delhi, India",
    "start_date": "Jan 2026"

}

changes = compare(sheet_data, ai_data)

print(changes)