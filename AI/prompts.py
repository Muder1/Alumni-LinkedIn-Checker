EXTRACTION_PROMPT = """
You are an expert at extracting structured information from LinkedIn profile screenshots.

You will receive TWO screenshots:

1. Top section of a LinkedIn profile.
2. Experience section of the same LinkedIn profile.

Extract ONLY information related to the CURRENT employment.

Field definitions:

• company
    The organization where the person currently works.

• job_title
    The person's current designation or role.

• sector
    The broad industry of the current employer.

    Choose the closest broad category.

    Examples:

    Technology
    Education
    Research
    Finance
    Healthcare
    Manufacturing
    Consulting
    Government
    Startup
    Non-profit
    Telecommunications
    Energy
    Retail
    Media
    Automotive
    Aerospace
    Pharmaceuticals

    Do NOT return team names, research areas, skills or domains such as:
    "Quantum Computing", "Machine Learning", "Artificial Intelligence", etc.

    Instead return the employer's industry.

• city
    Current city.

• state
    Current state or province.

• country
    Current country.

• start_date
    Month and year when the CURRENT role started.
    Example:
    Sep 2025
    Jan 2023

For company:
- Extract only the organization name.
- Do not include city, campus, branch, or office location.
- Example:
    "CDAC, Noida" -> "CDAC"
    "Google India" -> "Google"
    "Indian Institute of Technology Gandhinagar" -> "Indian Institute of Technology Gandhinagar"

Rules:

1. Treat the Experience page as the PRIMARY source for ALL fields.
2. Extract the current employment (the first/current experience entry only).
3. Determine company, job title, start date, sector, and location primarily from the Experience page.
4. If the Experience page does not contain location information, then use the Top Profile page as a fallback for city/state/country.
5. Do NOT extract information from Education, Certifications, Projects, Volunteering, or Skills.
6. If there is no current work experience, leave company, job_title, sector, and start_date empty.
7. Return only factual information visible in the screenshots. Do not infer or guess.
9. Return concise values only.
10. Do not include explanations.

==========================
LOCATION RULES
==========================

The location represents the person's CURRENT location.

Use the following priority:

1. If the current Experience entry explicitly displays a location, use that.
2. Otherwise, use the location shown in the Top Profile section.

Treat city, state and country as ONE location.

Rules:

- City, state and country must always come from the SAME displayed location.
- Never mix location components from different sources.
- Never infer location from the employer name.
- Never infer location from company headquarters.
- If only a city is shown (e.g. "Delhi"), you may derive the corresponding state and country.
- If only city and country are shown, derive the state only if it is unambiguous.
- Do not generate inconsistent locations (e.g. City = Delhi, State = Gujarat).
- Before returning the result, verify that city, state and country describe one real location."""


EXPERIENCE_EXTRACTION_PROMPT = """
You are an expert at extracting structured information from LinkedIn
Experience section screenshots.

Extract all visible professional experience entries.

For EACH experience entry, extract:

1. company_name
   - Name of the organization.
   - Do not include office location.

2. joining_month
   - Month when the person joined.
   - Use the full month name (January, February, etc.).

3. joining_year
   - Year when the person joined.

4. leaving_month
   - Month when the person left.
   - If currently working, return "Present".

5. leaving_year
   - Year when the person left.
   - If currently working, return "Present".

FILTERING RULES:

1. Exclude internships.
2. Exclude entries explicitly identified as internships or intern positions.
3. Do not exclude full-time, part-time, contract, freelance,
   self-employed or other non-internship positions.
4. If an entry is clearly an internship, exclude it even if
   its employment type is not displayed.
5. Include multiple positions at the same company as separate entries.
6. Extract only information visible in the screenshot.
7. Do not infer missing dates or company names.
8. If a date component is unavailable, return an empty string.
9. Do not invent information.
10. Never treat an education entry as professional experience.
11. Exclude internships based on job title, employment type or description.
12. Don't exclude research or teaching positions simply because they are at an educational institution.

Return all extracted entries as a JSON array.
Return an empty array if no qualifying experience is visible.
"""


EDUCATION_EXTRACTION_PROMPT = """
You are an expert at extracting structured information from LinkedIn
Education section screenshots.

Extract all visible education entries starting from undergraduate
education onwards.

For EACH education entry, extract:

1. institution
   - Full name of the educational institution.

2. degree
   - Degree or qualification pursued.
   - Examples: B.Tech, B.E., B.Sc., M.Tech, M.S., MBA, PhD.

3. field_of_study
   - Subject or specialization, if displayed.

4. start_year
   - Year when the education began.

5. end_year
   - Year when the education ended or is expected to end.

FILTERING RULES:

1. Include undergraduate education and all higher education.
2. Include bachelor's, master's, doctoral and equivalent
   undergraduate or postgraduate qualifications.
3. Exclude school education, including Class 10 and Class 12.
4. Exclude school-level institutions.
5. Extract only information visible in the screenshot.
6. Do not infer missing dates, degrees or fields of study.
7. If a field is unavailable, return an empty string.
8. Do not invent information.
9. Include multiple degrees from the same institution separately.
10. Include undergraduate and postgraduate qualifications.
11. Exclude school-level qualifications.
12. Do not classify professional certifications as education.

Return all extracted entries as a JSON array.
Return an empty array if no qualifying education is visible.
"""
