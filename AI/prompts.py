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