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

Rules:

1. Extract ONLY the CURRENT position.
2. Ignore previous jobs.
3. Ignore internships unless they are the current role.
4. Ignore education.
5. Do not infer information that is not visible.
6. If a field cannot be determined, return null.
7. Use the Experience section as the primary source for company, job title and start date.
8. Use the top profile section as the primary source for city, state and country.
9. Return concise values only.
10. Do not include explanations.
"""