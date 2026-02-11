from dotenv import load_dotenv
import os
from google import genai
from google.genai import types
import mimetypes

# Load environment variables
load_dotenv()

api_key = "AIzaSyB8utb9Uvfab7xocz1rZerH9WeLbrjzk58"


# Create Gemini client once
client = genai.Client(api_key=api_key)


def image_processingsample(path_to_image):
    # Read image as bytes
    with open(path_to_image, "rb") as f:
        image_bytes = f.read()

    # Auto-detect MIME type
    mime_type, _ = mimetypes.guess_type(path_to_image)

    if not mime_type:
        raise ValueError("Could not determine MIME type")

    # Call Gemini Vision model
    response = client.models.generate_content(
        model="gemini-2.5-flash",  # use stable model
        contents=[
            types.Part.from_bytes(
                data=image_bytes,
                mime_type=mime_type,
            ),
            "Caption this image in detail."
        ]
    )

    return response.text
