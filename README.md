# AI Lahore Day-Trip Planner

Langflow agent + FastAPI backend + simple HTML page.
Itineraries are based on saved estimates in `lahore_venues.txt` (6 venue cards and a travel table).

## Architecture
Web page -> FastAPI backend (`app.py`) -> Langflow flow (Chat Input, venue notes, Web Search, Prompt Template, Google Generative AI, Chat Output) -> result + sources shown on the page.

## Setup
1. Start Langflow and import the flow from `flow.json` (add your own Google API key and search settings inside Langflow; no keys are stored in this repo).
2. In Langflow open Share -> API access to get the flow ID, and create a Langflow API key.
3. Copy `.env.example` to `.env` and fill in the values.
4. Install and run:

```
pip install -r requirements.txt
uvicorn app:app --reload
```

5. Open http://127.0.0.1:8000

## Notes
- One model request and one web search per form submission.
- Hours, fees and travel values are saved estimates. Lahore Museum hours and the first-Monday closure come from its official website; other values are marked ESTIMATE and must be verified before visiting.
- Keep API keys out of the repository (`.env` is git-ignored).
