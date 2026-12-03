from PIL import Image
from google import genai
from pydantic import BaseModel, Field
from typing import Optional, List

from config import GEMINI_API_KEY, AI_MODEL
from AI.prompts import (
    EXTRACTION_PROMPT,
    EXPERIENCE_EXTRACTION_PROMPT,
    EDUCATION_EXTRACTION_PROMPT
)
from logger import logger


client = genai.Client(api_key=GEMINI_API_KEY)


# ==========================================
# EXISTING CURRENT EMPLOYMENT SCHEMA
# ==========================================

class LinkedInInfo(BaseModel):

    company: Optional[str] = Field(default=None)
    job_title: Optional[str] = Field(default=None)
    sector: Optional[str] = Field(default=None)
    city: Optional[str] = Field(default=None)
    state: Optional[str] = Field(default=None)
    country: Optional[str] = Field(default=None)
    start_date: Optional[str] = Field(default=None)


# ==========================================
# EXPERIENCE SCHEMAS
# ==========================================

class ExperienceEntry(BaseModel):

    company_name: str = ""
    joining_month: str = ""
    joining_year: str = ""
    leaving_month: str = ""
    leaving_year: str = ""


class ExperienceList(BaseModel):

    experiences: List[ExperienceEntry] = Field(default_factory=list)


# ==========================================
# EDUCATION SCHEMAS
# ==========================================

class EducationEntry(BaseModel):

    institution: str = ""
    degree: str = ""
    field_of_study: str = ""
    start_year: str = ""
    end_year: str = ""


class EducationList(BaseModel):

    education: List[EducationEntry] = Field(default_factory=list)


# ==========================================
# EXISTING CURRENT EMPLOYMENT EXTRACTION
# ==========================================

def extract_profile(top_image, experience_image):

    try:

        logger.info(f"Top Screenshot: {top_image}")
        logger.info(f"Experience Screenshot: {experience_image}")

        with Image.open(top_image) as top, Image.open(experience_image) as experience:

            logger.info("Sending current employment request to Gemini...")

            response = client.models.generate_content(
                model=AI_MODEL,
                contents=[
                    EXTRACTION_PROMPT,
                    top,
                    experience
                ],
                config={
                    "response_mime_type": "application/json",
                    "response_schema": LinkedInInfo,
                    "temperature": 0
                }
            )

            logger.info("Gemini response received.")

            data = response.parsed.model_dump()

            logger.info("Current employment extraction completed.")

            return {
                key: (value if value is not None else "")
                for key, value in data.items()
            }

    except Exception:

        logger.exception("Current employment extraction failed.")

        return None


# ==========================================
# EXPERIENCE EXTRACTION
# ==========================================

def extract_experience(experience_image):

    try:

        logger.info(
            f"Extracting Experience from: {experience_image}"
        )

        with Image.open(experience_image) as image:

            response = client.models.generate_content(
                model=AI_MODEL,
                contents=[
                    EXPERIENCE_EXTRACTION_PROMPT,
                    image
                ],
                config={
                    "response_mime_type": "application/json",
                    "response_schema": ExperienceList,
                    "temperature": 0
                }
            )

            if response.parsed is None:
                logger.error("Gemini returned no Experience data.")
                return None

            data = response.parsed.model_dump()

            experiences = data.get("experiences", [])

            logger.info(
                f"Extracted {len(experiences)} experience entries."
            )

            return experiences

    except Exception:

        logger.exception("Experience extraction failed.")

        return None


# ==========================================
# EDUCATION EXTRACTION
# ==========================================

def extract_education(education_image):

    try:

        logger.info(
            f"Extracting Education from: {education_image}"
        )

        with Image.open(education_image) as image:

            response = client.models.generate_content(
                model=AI_MODEL,
                contents=[
                    EDUCATION_EXTRACTION_PROMPT,
                    image
                ],
                config={
                    "response_mime_type": "application/json",
                    "response_schema": EducationList,
                    "temperature": 0
                }
            )

            if response.parsed is None:
                logger.error("Gemini returned no Education data.")
                return None

            data = response.parsed.model_dump()

            education = data.get("education", [])

            logger.info(
                f"Extracted {len(education)} education entries."
            )

            return education

    except Exception:

        logger.exception("Education extraction failed.")

        return None
