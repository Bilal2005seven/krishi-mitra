from google import genai
from google.genai import types
from dotenv import load_dotenv
import os
import json
import time

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GOOGLE_API_KEY")
)


def detect_disease(image_path: str):

    if not image_path:
        return {"error": "No image provided"}

    try:
        with open(image_path, "rb") as f:
            image_bytes = f.read()

    except Exception as e:
        return {
            "error": f"Image error: {str(e)}"
        }


    prompt = """
    Return ONLY valid JSON.

    {
      "disease_name":"",
      "confidence":"",
      "causes":[""],
      "treatment_steps":[""],
      "prevention_tips":[""]
    }

    Do not include markdown.
    Do not add text outside JSON.
    """


    delays = [5,15,35]

    for delay in delays:

        try:

            response = client.models.generate_content(
                model="gemini-3-flash-preview",
                contents=[
                    types.Part.from_bytes(
                        data=image_bytes,
                        mime_type="image/jpeg"
                    ),
                    prompt
                ],
                config={
                    "response_mime_type":"application/json"
                }
            )

            try:
                return json.loads(response.text)

            except Exception:
                return {
                    "raw_response": response.text
                }


        except Exception as e:

            if "429" in str(e):
                time.sleep(delay)
                continue

            return {
                "error": f"API error: {str(e)}"
            }


    return {
        "error":"Quota retry failed"
    }