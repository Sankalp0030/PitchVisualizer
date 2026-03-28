import os
import httpx
from dotenv import load_dotenv
from app.utils.parser import extract_json_from_response

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

API_URL = "https://api.groq.com/openai/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {GROQ_API_KEY}",
    "Content-Type": "application/json"
}


async def detect_tone(text: str):
    system_content = """"
You are a visual storytelling assistant.

Extract a complete visual foundation for a storyboard.

Return ONLY valid JSON with EXACT structure:
{
  "emotion": "...",
  "palette": "hex1,hex2,hex3",
  "lighting": "...",
  "style_signature": "...",
  "main_subject": {
    "role": "...",
    "appearance": "...",
    "environment": "..."
  }
}

RULES:
- No explanations
- No markdown
- Only JSON
- Subject must be consistent across scenes
- Appearance must be detailed and reusable
- Palette must match emotion
- Lighting must match mood
"""
    user_content = f"""
Analyze the narrative and extract a visual tone + main subject.

Focus on:
- emotional atmosphere
- environment mood
- visual aesthetics

Narrative:
{text}
"""

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            API_URL,
            headers=headers,
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [
                    {
                        "role": "system",
                        "content": system_content
                    },
                    {
                        "role": "user",
                        "content": user_content
                    }
                ],
                "max_tokens": 200,
                "temperature": 0.3
            }
        )

    data = response.json()
    print("GROQ RESPONSE:", data)

    return extract_json_from_response(data)