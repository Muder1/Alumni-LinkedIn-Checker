from AI.extractor import extract_experience, extract_education

experience = extract_experience(
    "screenshots/experience/test.png"
)

education = extract_education(
    "screenshots/education/test.png"
)

print("\nEXPERIENCE:")
print(experience)

print("\nEDUCATION:")
print(education)