
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import os

app = FastAPI(title="AI Lahore Day-Trip Planner")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

LANGFLOW_URL = "http://127.0.0.1:7860/api/v2/workflows"
FLOW_ID = "0de6c6b3-064a-4b3e-ae23-4673d4e2c3fd"

class TripRequest(BaseModel):
    user_input: str

@app.get("/")
def home():
    return {"message": "AI Lahore Day-Trip Planner is running!"}

@app.post("/plan")
def plan_trip(request: TripRequest):
    api_key = os.getenv("LANGFLOW_API_KEY")

    if not api_key:
        raise HTTPException(status_code=500, detail="Langflow API key is missing")

    try:
        response = requests.post(
            LANGFLOW_URL,
            json={
                "flow_id": FLOW_ID,
                "input_value": request.user_input
            },
            headers={
                "Content-Type": "application/json",
                "x-api-key": api_key
            },
            timeout=120
        )
        response.raise_for_status()
        data = response.json()
        return {"result": data["outputs"]["ChatOutput-Z0gjd"]["content"]}

    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail=str(e))
