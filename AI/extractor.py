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
        description="Current employer only"
    )

    job_title: Optional[str] = Field(
        default=None,
        description="Current job title only"
    )

    location: Optional[str] = Field(
        default=None,
        description="Current location"
    )

    start_date: Optional[str] = Field(
        default=None,
        description="Start date of the current position"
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

            return response.parsed.model_dump()

    except Exception as e:

        print(f"Gemini Error: {e}")

        return None