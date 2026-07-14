from AI.extractor import extract_profile

data = extract_profile(
    "screenshots/top/1.png",
    "screenshots/experience/1.png"
)

if data:
    print("\n===== Extracted Data =====\n")

    for key, value in data.items():
        print(f"{key:12}: {value}")

else:
    print("Extraction failed.")