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


async def generate_scenes(text: str, tone: dict):
    subject = tone.get("main_subject", {})
    # Handle appearance/environment as either dict or str
    appearance = subject.get("appearance", {})
    environment = subject.get("environment", {})

    if isinstance(appearance, dict):
        appearance_text = ", ".join([f"{k}: {v}" for k, v in appearance.items()])
    else:
        appearance_text = str(appearance)

    if isinstance(environment, dict):
        environment_text = ", ".join([f"{k}: {v}" for k, v in environment.items()])
    else:
        environment_text = str(environment)

    system_prompt = f"""
You are a cinematic storyboard generator.

Convert a narrative into 3–5 sequential visual scenes.

MAIN SUBJECT (must remain consistent):
Role: {subject.get("role")}
Appearance: {appearance_text}
Environment: {environment_text}

VISUAL STYLE:
Emotion: {tone.get("emotion")}
Palette: {tone.get("palette")}
Lighting: {tone.get("lighting")}
Style: {tone.get("style_signature")}

Each scene must include:
- caption: short title of the moment
- prompt: detailed visual description for image generation

STRICT RULES:
- ALL scenes must include the SAME main subject
- Do NOT change subject appearance
- Keep environment visually consistent
- Each scene should feel like a continuation
- Include camera framing (wide shot, close-up, over-the-shoulder)
- Prompts must be cinematic and highly descriptive
- Explicitly mention the subject appearance in EACH prompt

Return ONLY a JSON array of scenes.
"""

    user_prompt = f"""
Break this story into cinematic storyboard scenes:

{text}
"""

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            API_URL,
            headers=headers,
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                "temperature": 0.4,
                "max_tokens": 800
            }
        )

    data = response.json()
    print("SCENE RESPONSE:", data)

    return extract_json_from_response(data)