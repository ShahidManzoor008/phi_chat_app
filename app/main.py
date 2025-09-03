import os
import requests
import json
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI()

# 📂 Paths
BASE_DIR = os.path.dirname(__file__)
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# 📝 Schema
class ChatRequest(BaseModel):
    message: str

# 🌐 UI
@app.get("/")
async def get_chat(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# 🤖 Chat endpoint
@app.post("/chat")
async def chat(req: ChatRequest):
    body = {
        "prompt": f"User: {req.message}\nAssistant:",
        "stream": True,
        "n_predict": 128
    }

    try:
        resp = requests.post("http://127.0.0.1:8080/completion", json=body, stream=True)
        resp.raise_for_status()
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"⚠️ Llama server error: {str(e)}")

    def event_stream():
        try:
            for line in resp.iter_lines(decode_unicode=True):
                if not line or not line.startswith("data:"):
                    continue
                try:
                    payload = json.loads(line[len("data:"):].strip())
                    content = payload.get("content", "")
                    if content:
                        yield content
                except Exception:
                    continue
        finally:
            resp.close()

    return StreamingResponse(event_stream(), media_type="text/plain")
