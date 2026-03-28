from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.routes import router
from app.services.http_client import client

app = FastAPI()

app.include_router(router)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.on_event("shutdown")
async def shutdown_event():
    await client.aclose()
