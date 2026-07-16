import re
from typing import Dict

def normalize(value):

    if value is None:
        return ""
    
    value = value.lower().strip()
    value = re.sub(r"[^\w\s]","",value)
    value = re.sub(r"\s+"," ",value)

    return value

FIELDS = [
    "company",
    "job_title",
    "location",
    'start_date'
]


def compare(old_data: Dict, new_data: Dict):

    changes = {}

    for field in FIELDS:

        old = old_data.get(field)
        new = new_data.get(field)

        if normalize(old) != normalize(new):

            changes[field] = {
                'changed': True,
                'old':old,
                'new':new
            }
    
    return changes

