import os

from dotenv import load_dotenv
from google import genai

# Load environment variables from backend/.env
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"


def explain_suspicious_traffic(
    user_id,
    ip_address,
    click_count,
    reason
):
    prompt = f"""
    You are an advertising traffic quality analyst.

    Analyse this suspicious advertising activity:

    User ID: {user_id}
    IP Address: {ip_address}
    Click Count: {click_count}
    Detection Reason: {reason}

    Provide:
    1. A short explanation of why this activity is suspicious.
    2. Potential impact on the advertising campaign budget.
    3. Three recommended investigation steps.

    Important: Treat this as a potential anomaly, not confirmed fraud.
    Keep the response professional and concise.
    """

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        return response.text or "No explanation generated."

    except Exception as error:
        print(f"Gemini API error: {error}")
        return "AI explanation is temporarily unavailable."