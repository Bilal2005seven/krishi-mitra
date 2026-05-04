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
                model="gemini-2.0-flash",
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


# =========================
# Chat Follow-up (LangChain)
# =========================

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

chat_model = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0.7,
)


def chat_followup(disease_context: dict, question: str) -> str:
    """
    AI follow-up chat using LangChain + Gemini-3-preview.
    Takes the disease diagnosis context and a user question,
    returns an expert agricultural answer.
    """

    system_prompt = (
        "You are an expert agricultural plant pathologist and crop doctor. "
        "A farmer has uploaded a crop image and received the diagnosis below. "
        "Answer their follow-up question clearly and concisely in 2-4 sentences. "
        "Be practical and actionable. If you don't know, say so honestly.\n\n"
        f"DIAGNOSIS CONTEXT:\n"
        f"Disease: {disease_context.get('disease_name', 'Unknown')}\n"
        f"Confidence: {disease_context.get('confidence', 'N/A')}\n"
        f"Causes: {disease_context.get('causes', [])}\n"
        f"Treatment: {disease_context.get('treatment_steps', [])}\n"
        f"Prevention: {disease_context.get('prevention_tips', [])}\n"
    )

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=question),
    ]

    delays = [5, 15, 35]

    for delay in delays:
        try:
            response = chat_model.invoke(messages)
            return response.content
        except Exception as e:
            if "429" in str(e):
                time.sleep(delay)
                continue
            return f"Sorry, I couldn't process your question: {str(e)}"

    return "Sorry, the AI service is currently busy. Please try again later."