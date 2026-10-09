from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from typing import Optional
from workflow import app_graph

app = FastAPI(
    title="Multi-Agent Security Operations Center",
    description="Multi-Agent LLM Incident Detection System powered by LangGraph & Gemini"
)

# Mount static files and configure templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# API input model
class IncidentAnalysisRequest(BaseModel):
    email_content: Optional[str] = Field(
        default="",
        examples=["Urgent: Reset password at http://fake-login.com"]
    )
    file_metadata: Optional[str] = Field(
        default="",
        examples=["hash: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855.exe"]
    )
    network_traffic: Optional[str] = Field(
        default="",
        examples=["SYN Flood detected on port 80/443"]
    )
    web_payload: Optional[str] = Field(
        default="",
        examples=["POST /login payload: ' OR 1=1 --"]
    )
    system_endpoint_logs: Optional[str] = Field(
        default="",
        examples=["50 failed login attempts for user admin"]
    )


@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Render the dashboard UI."""
    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


@app.post("/api/v1/analyze")
async def analyze_incident(payload: IncidentAnalysisRequest):
    """Run multi-agent security analysis."""

    raw_input = {
        "email": payload.email_content,
        "file_hash": payload.file_metadata,
        "network_logs": payload.network_traffic,
        "web_logs": payload.web_payload,
        "system_logs": payload.system_endpoint_logs,
    }

    initial_state = {
        "raw_input": raw_input,
        "detection_findings": {},
        "consolidated_evidence": [],
        "moderator_summary": "",
        "debate_history": [],
        "debate_round": 1,
        "max_debate_rounds": 2,
        "final_report": None,
    }

    result = app_graph.invoke(initial_state)

    return JSONResponse(
        content={
            "status": "success",
            "findings": {
                key: value.model_dump()
                for key, value in result["detection_findings"].items()
            },
            "moderator_summary": result["moderator_summary"],
            "final_report": (
                result["final_report"].model_dump()
                if result["final_report"]
                else None
            ),
        }
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
