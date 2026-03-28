import httpx
import uuid
import os
from urllib.parse import quote

async def generate_image(prompt: str):
    os.makedirs("app/static/images", exist_ok=True)

    clean_prompt = prompt.strip()

    encoded = quote(clean_prompt[:200], safe="")

    url = f"https://image.pollinations.ai/prompt/{encoded}"

    params = {
        "width": 1024,
        "height": 1024
    }

    print("CALLING URL:", url)

    async with httpx.AsyncClient(timeout=90.0) as client:
        response = await client.get(url, params=params, follow_redirects=True)

    content_type = response.headers.get("content-type", "")

    if response.status_code == 200 and "image" in content_type:
        filename = f"app/static/images/{uuid.uuid4()}.png"
        with open(filename, "wb") as f:
            f.write(response.content)

        return filename.replace("app/", "/")

    print("ERROR:", response.text[:300])
    return None