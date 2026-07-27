import os
from pathlib import Path

from logger import logger
from config import PROFILE_PATH

REQUIRED_DIRS = [
    "logs",
    "screenshots",
]

REQUIRED_FILES = [
    ".env",
    "credentials.json",
]

REQUIRED_ENV_VARS = [
    "GEMINI_API_KEY",
]


def validate_startup():
    """
    Validates the project setup before starting the scan.
    Creates required directories if they do not exist.
    Raises FileNotFoundError if a critical resource is missing.
    """

    logger.info("=" * 50)
    logger.info("Running startup validation...")
    logger.info("=" * 50)

    # --------------------------------------------------
    # Required files
    # --------------------------------------------------
    for file in REQUIRED_FILES:
        if not Path(file).exists():
            raise FileNotFoundError(
                f"Required file '{file}' not found."
            )
        logger.info(f"✓ {file}")

    # --------------------------------------------------
    # Required directories
    # --------------------------------------------------
    for directory in REQUIRED_DIRS:
        Path(directory).mkdir(parents=True, exist_ok=True)
        logger.info(f"✓ {directory}/")

    # --------------------------------------------------
    # Browser profile
    # --------------------------------------------------
    profile = Path(PROFILE_PATH)

    if not profile.exists():
        raise FileNotFoundError(
            "Browser profile not found.\n"
            "Run 'python login.py' before starting the monitor."
        )

    logger.info("✓ Browser profile")

    for var in REQUIRED_ENV_VARS:
        if not os.getenv(var):
            raise EnvironmentError(
                f"Environment variable '{var}' is missing."
            )
        logger.info(f"✓ {var}")

    logger.info("Startup validation completed successfully.\n")