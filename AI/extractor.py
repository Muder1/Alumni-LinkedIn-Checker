from PIL import Image
from google import genai
from pydantic import BaseModel, Field
from typing import Optional
import logging


from config import GEMINI_API_KEY, AI_MODEL
from AI.prompts import EXTRACTION_PROMPT

client = genai.Client(api_key=GEMINI_API_KEY)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

logger = logging.getLogger(__name__)

class LinkedInInfo(BaseModel):

    company: Optional[str] = Field(
        default=None,
        description="Current employer"
    )

    job_title: Optional[str] = Field(
        default=None,
        description="Current job title"
    )

    sector: Optional[str] = Field(
        default=None,
        description="Industry or sector of the current employer (e.g. Technology, Education, Research, Finance, Healthcare, Manufacturing, Consulting, Government, Startup, Non-profit)"
    )

    city: Optional[str] = Field(
        default=None,
        description="Current city"
    )

    state: Optional[str] = Field(
        default=None,
        description="Current state or province"
    )

    country: Optional[str] = Field(
        default=None,
        description="Current country"
    )

    start_date: Optional[str] = Field(
        default=None,
        description="Month and year when the current role started"
    )


def extract_profile(top_image, experience_image):

    try:

        logger.info("Opening images...")

        with Image.open(top_image) as top, Image.open(experience_image) as experience:

            logger.info("Calling Gemini...")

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

            logger.info("Gemini responded!")

            data = response.parsed.model_dump()

            return {
                key: (value if value is not None else "")
                for key, value in data.items()
            }

    except Exception as e:

        logger.exception(f"Gemini Error: {e}")

        return None