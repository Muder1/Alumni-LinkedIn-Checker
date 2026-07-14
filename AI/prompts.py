EXTRACTION_PROMPT = """
You are extracting structured information from two LinkedIn screenshots.

Screenshot 1
- Top section of the LinkedIn profile.

Screenshot 2
- Experience page.

Your task is to extract ONLY the CURRENT employment information.

Rules:

1. Company must be the employer of the current role.
2. Job title must belong to the current role.
3. Location must be the current profile location.
4. Start date must be the starting month and year of the current role.
5. Ignore internships, previous jobs and education unless they are the current role.
6. Never infer information.
7. Return null if a field cannot be determined.

Return only the structured response.
"""