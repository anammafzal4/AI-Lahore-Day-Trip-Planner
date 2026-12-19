import os
import re

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

load_dotenv()

LANGFLOW_URL = os.getenv("LANGFLOW_URL", "http://127.0.0.1:7860").rstrip("/")
FLOW_ID = os.getenv("LANGFLOW_FLOW_ID", "")
API_KEY = os.getenv("LANGFLOW_API_KEY", "")

# Venue cards used as sources (IDs match lahore_venues.txt)
VENUES = {
    "V1": "Lahore Museum",
    "V2": "Lahore Fort (Shahi Qila)",
    "V3": "Badshahi Mosque",
    "V4": "Lahore Zoo",
    "V5": "Shalimar Gardens",
    "V6": "Minar-e-Pakistan",
}

app = FastAPI(title="AI Lahore Day-Trip Planner")


class PlanRequest(BaseModel):
    question: str
    search: bool = False


@app.get("/")
def home():
    return FileResponse("index.html")


@app.post("/api/plan")
async def plan(req: PlanRequest):
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Please enter a question.")
    if not FLOW_ID or not API_KEY:
        raise HTTPException(status_code=500, detail="Set LANGFLOW_FLOW_ID and LANGFLOW_API_KEY in .env")

    url = f"{LANGFLOW_URL}/api/v1/run/{FLOW_ID}?stream=false"
    headers = {"x-api-key": API_KEY, "Content-Type": "application/json"}
    payload = {"input_value": question, "input_type": "chat", "output_type": "chat"}

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            resp = await client.post(url, json=payload, headers=headers)
        resp.raise_for_status()
        data = resp.json()
        text = data["outputs"][0]["outputs"][0]["results"]["message"]["text"]
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=502, detail=f"Langflow error {e.response.status_code}: {e.response.text[:300]}")
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Could not read Langflow response: {e}")

    used = sorted({vid for vid in VENUES if re.search(rf"\b{vid}\b", text)})
    sources = [
        {"title": f"lahore_venues.txt - {vid} {VENUES[vid]}", "id": vid} for vid in used
    ]
    return {
        "itinerary": text,
        "sources": sources,
        "note": "Based on saved estimates. Verify official hours and closure notices before visiting.",
        "search_requested": req.search,
    }
