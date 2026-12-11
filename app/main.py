from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncGenerator, Dict, List, Literal

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.ai.duplicate import find_similar_complaints
from app.ai.hybrid_engine import hybrid_ai
from app.auth import authenticate_admin, create_access_token, get_current_admin
from app.config import settings
from app.database import init_db, insert_complaint, list_complaints, update_complaint_status


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    init_db()
    yield


app = FastAPI(title="Hybrid Complaint AI System", version="1.0.0", lifespan=lifespan)

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class ComplaintCreate(BaseModel):
    title: str = Field(..., min_length=4, max_length=160)
    description: str = Field(..., min_length=10, max_length=4000)


class LoginRequest(BaseModel):
    username: str
    password: str


class StatusUpdateRequest(BaseModel):
    status: Literal["Open", "In Progress", "Resolved", "Duplicate"]


@app.get("/", include_in_schema=False)
def serve_frontend() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health_check() -> Dict[str, Any]:
    return {
        "status": "ok",
        "llm_adapter_enabled": bool(settings.LLM_API_KEY),
        "duplicate_threshold": settings.DUPLICATE_THRESHOLD,
    }


@app.post("/api/complaints/check-duplicates")
def check_duplicates(payload: ComplaintCreate) -> Dict[str, Any]:
    existing = list_complaints()
    matches = find_similar_complaints(payload.title, payload.description, existing)
    return {"matches": matches}


@app.post("/api/complaints", status_code=status.HTTP_201_CREATED)
def submit_complaint(payload: ComplaintCreate) -> Dict[str, Any]:
    existing = list_complaints()
    similar = find_similar_complaints(payload.title, payload.description, existing)
    ai_output = hybrid_ai.process(payload.title, payload.description)

    record = {
        "title": payload.title.strip(),
        "description": payload.description.strip(),
        "language": ai_output["language"],
        "category": ai_output["category"],
        "priority": ai_output["priority"],
        "department": ai_output["department"],
        "summary": ai_output["summary"],
        "ai_mode": ai_output["ai_mode"],
        "status": "Open",
        "similar_complaints": similar,
    }
    return insert_complaint(record)


@app.post("/api/auth/login")
def admin_login(payload: LoginRequest) -> Dict[str, str]:
    if not authenticate_admin(payload.username, payload.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin username or password",
        )
    token = create_access_token(subject=payload.username)
    return {"access_token": token, "token_type": "bearer"}


@app.get("/api/admin/complaints")
def admin_list_complaints(
    admin: Dict[str, str] = Depends(get_current_admin),
) -> Dict[str, Any]:
    items: List[Dict[str, Any]] = list_complaints()
    stats = {
        "total": len(items),
        "open": sum(1 for c in items if c["status"] == "Open"),
        "high_priority": sum(1 for c in items if c["priority"] == "High"),
        "with_duplicates": sum(1 for c in items if len(c["similar_complaints"]) > 0),
    }
    return {"admin": admin["username"], "stats": stats, "complaints": items}


@app.patch("/api/admin/complaints/{complaint_id}/status")
def admin_update_status(
    complaint_id: int,
    payload: StatusUpdateRequest,
    admin: Dict[str, str] = Depends(get_current_admin),
) -> Dict[str, Any]:
    updated = update_complaint_status(complaint_id, payload.status)
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Complaint not found",
        )
    return updated
