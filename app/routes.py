from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from app.services.tone import detect_tone
from app.services.scene import generate_scenes
from app.services.image import generate_image

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


class StoryRequest(BaseModel):
    text: str


@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        name="index.html",
        context={"request": request},
        request=request
    )


@router.post("/generate")
async def generate_storyboard(req: StoryRequest):
    tone = await detect_tone(req.text)
    scenes = await generate_scenes(req.text, tone)

    print("SCENES TYPE:", type(scenes))
    if isinstance(scenes, list) and scenes:
        print("FIRST ITEM:", scenes[0], type(scenes[0]))

    # 🖼️ Generate images robustly
    for scene in scenes:
        if isinstance(scene, dict):
            prompt = scene.get("prompt", "")
            image_path = await generate_image(prompt)
            scene["image"] = image_path
        else:
            print("Invalid scene:", scene)
            continue

    return {
        "tone": tone,
        "scenes": scenes
    }
