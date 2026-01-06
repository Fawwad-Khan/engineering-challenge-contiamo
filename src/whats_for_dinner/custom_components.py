import base64
import io
import logging
from typing import Any, BinaryIO, Dict, Iterable

import openai
from haystack import component
from openai.types.chat import ChatCompletionMessageParam
from PIL import Image

# Get logger for this module
logger = logging.getLogger(__name__)


@component()
class ExtractFoodItemsFromImage:
    """Extracts food ingredients visible in a given image."""

    def __init__(self, api_key: str):
        """Initialize with OpenAI API key."""
        self.client = openai.OpenAI(api_key=api_key)
        self.model = "gpt-4o"

    @component.output_types(ingredients=str)
    def run(self, image_file: BinaryIO | None) -> Dict[str, Any]:
        """
        Extract ingredients from an image file.

        Args:
            image_file: A file-like object containing the image data

        Returns:
            Dictionary with extracted ingredients
        """
        if image_file is None:
            return {"ingredients": ""}

        # Convert image to base64
        image_base64 = self.file_to_base64(image_file)

        if not image_base64:
            return {"ingredients": ""}

        messages: Iterable[ChatCompletionMessageParam] = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "List the visible food ingredients as a comma separated list. Only list ingredients, not dishes or prepared foods. do not include any code fences.",
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{image_base64}",
                            "detail": "high",
                        },
                    },
                ],
            },
        ]

        try:
            logger.debug("Calling OpenAI API for image ingredient extraction")
            response = self.client.chat.completions.create(
                model=self.model, messages=messages, stream=False
            )
            content = response.choices[0].message.content
            logger.warning(f"Successfully extracted ingredients from image: {content}")
            return {"ingredients": content}
        except Exception as e:
            logger.error(f"Error calling OpenAI API: {e}", exc_info=True)
            return {"ingredients": ""}

    def file_to_base64(self, image_file: BinaryIO) -> str | None:
        """
        Read image from file-like object and convert to base64 string.

        Args:
            image_file: File-like object containing image data

        Returns:
            Base64 encoded string of the image
        """
        try:
            # Read the image data
            image_data = image_file.read()

            # Reset file pointer if possible
            if hasattr(image_file, "seek"):
                image_file.seek(0)

            # Open image from bytes
            img = Image.open(io.BytesIO(image_data))

            # Convert to RGB if needed
            if img.mode != "RGB":
                img = img.convert("RGB")

            # Save as JPEG to bytes
            output_buffer = io.BytesIO()
            img.save(output_buffer, format="JPEG", quality=85)
            output_buffer.seek(0)

            # Encode to base64
            return base64.b64encode(output_buffer.getvalue()).decode("utf-8")

        except Exception as e:
            logger.error(f"Error processing image: {e}", exc_info=True)
            return None
