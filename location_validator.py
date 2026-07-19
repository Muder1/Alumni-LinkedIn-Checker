from functools import lru_cache
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderServiceError, GeocoderTimedOut
import time
import re

geolocator = Nominatim(user_agent="linkedin-location-validator")


def normalize(value):
    if value is None:
        return ""

    value = str(value).strip().lower()

    value = re.sub(r"[^\w\s]", "", value)
    value = re.sub(r"\s+", " ", value)

    return value


@lru_cache(maxsize=1024)
def validate_location(city="", state="", country=""):
    """
    Validate whether the given city/state/country combination
    refers to a real location.

    Returns:
        True  -> Valid location
        False -> Invalid / inconsistent location
    """

    city = normalize(city)
    state = normalize(state)
    country = normalize(country)

    # Nothing to validate
    if not any([city, state, country]):
        return True

    query = ", ".join(filter(None, [city, state, country]))

    try:

        location = geolocator.geocode(
            query,
            addressdetails=True,
            exactly_one=True,
            timeout=10
        )

        # Respect Nominatim usage policy
        time.sleep(1)

        if location is None:
            return False

        address = location.raw.get("address", {})

        detected_city = normalize(
            address.get("city")
            or address.get("town")
            or address.get("village")
            or address.get("municipality")
            or address.get("county")
            or ""
        )

        detected_state = normalize(address.get("state", ""))
        detected_country = normalize(address.get("country", ""))

        # Handle alternate state names
        aliases = {
            "nct of delhi": "delhi",
            "national capital territory of delhi": "delhi",
        }

        detected_state = aliases.get(detected_state, detected_state)
        state = aliases.get(state, state)

        # Validate only fields supplied by AI

        if city and detected_city != city:
            return False

        if state and detected_state != state:
            return False

        if country and detected_country != country:
            return False

        return True

    except (GeocoderTimedOut, GeocoderServiceError):
        # If the service is temporarily unavailable,
        # don't reject the update.
        return True

    except Exception:
        return False