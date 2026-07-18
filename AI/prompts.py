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

1. Treat the Experience page as the PRIMARY source for ALL fields.
2. Extract the current employment (the first/current experience entry only).
3. Determine company, job title, start date, sector, and location primarily from the Experience page.
4. If the Experience page does not contain location information, then use the Top Profile page as a fallback for city/state/country.
5. Do NOT extract information from Education, Certifications, Projects, Volunteering, or Skills.
6. If there is no current work experience, leave company, job_title, sector, and start_date empty.
7. Return only factual information visible in the screenshots. Do not infer or guess.
9. Return concise values only.
10. Do not include explanations.

Location Extraction Rules:

LOCATION EXTRACTION RULES

1. Treat city, state, and country as ONE location.
2. Extract them from the SAME source only.
3. Never combine city from one source and state/country from another.
4. If the experience entry explicitly shows a location, extract city, state, and country from that location only.
5. If the experience entry has no location, use the profile location as a whole (city, state, country together).
6. If only part of a location is visible (e.g. only city or only state), use smaller entity to find bigger entity. For example, use city to find state and country.
7. Never infer a state from the employer's name.
8. Never infer a city from the employer's location.
"""