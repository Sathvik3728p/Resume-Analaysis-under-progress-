import os
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")

def analyze_resume(text):
    prompt = f"""
    You are an expert resume reviewer.
    Analyze the resume below and reply with ONLY a JSON object
    in exactly this shape:

    {{
      "ats_score": 0,
      "headline": "short verdict, max 4 words",
      "summary": "2-3 sentence overall summary",
      "scores": {{
        "ats_compatibility": 0,
        "skills_match": 0,
        "content_quality": 0,
        "format_structure": 0
      }},
      "strengths": ["...", "..."],
      "weaknesses": ["...", "..."],
      "suggestions": ["...", "..."]
    }}

    All scores are whole numbers from 0 to 100.
    Give 3 to 5 items in each list.

    Resume:

    {text}
    """

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config={"response_mime_type": "application/json"},
    )

    return json.loads(response.text)