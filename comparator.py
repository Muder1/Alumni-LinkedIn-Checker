import re
from typing import Dict
from location_validator import validate_location


def normalize(value):

    if value is None:
        return ""

    if value == 0 or value == "0":
        return ""

    value = str(value)

    value = value.lower().strip()
    value = re.sub(r"[^\w\s]", "", value)
    value = re.sub(r"\s+", " ", value)

    return value


FIELDS = [
    "company",
    "job_title",
    "sector",
    "city",
    "state",
    "country",
    "start_date"
]


LOCATION_FIELDS = {"city", "state", "country"}


def compare(old_data: Dict, new_data: Dict):

    changes = {}

    # -----------------------------------------
    # Validate AI location once
    # -----------------------------------------

    location_valid = True

    city = new_data.get("city", "")
    state = new_data.get("state", "")
    country = new_data.get("country", "")

    # Only validate if AI is attempting to change location
    if any(normalize(x) for x in [city, state, country]):

        result = validate_location(city, state, country)

        if result["valid"]:
            # Canonicalize location
            new_data["city"] = result["city"]
            new_data["state"] = result["state"]
            new_data["country"] = result["country"]
        else:
            location_valid = False

    # -----------------------------------------
    # Compare fields
    # -----------------------------------------

    for field in FIELDS:

        old = old_data.get(field)
        new = new_data.get(field)

        # Never overwrite populated sheet with blank AI
        if normalize(new) == "":
            continue

        # Ignore invalid location completely
        if field in LOCATION_FIELDS and not location_valid:
            continue

        if normalize(old) != normalize(new):

            changes[field] = {
                "changed": True,
                "old": old,
                "new": new
            }

    return changes