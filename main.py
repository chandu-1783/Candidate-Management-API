from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, EmailStr
from enum import Enum
from typing import Optional
from uuid import uuid4
from datetime import datetime
import os
import json

app = FastAPI(
    title="Candidate Management API",
    description="A simple backend API to manage candidates for a recruitment system.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = r"C:\Users\HI\Downloads\candidate"
DB_FILE = os.path.join(BASE_DIR, "candidates_db.json")


# ── JSON file helpers ─────────────────────────────────────────────────────────

def load_db() -> dict:
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_db(data: dict):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


# ── Enums & Models ────────────────────────────────────────────────────────────

class StatusEnum(str, Enum):
    applied = "applied"
    interview = "interview"
    selected = "selected"
    rejected = "rejected"

class CandidateCreate(BaseModel):
    name: str
    email: EmailStr
    skill: str
    status: StatusEnum = StatusEnum.applied

class StatusUpdate(BaseModel):
    status: StatusEnum

class Candidate(BaseModel):
    id: str
    name: str
    email: EmailStr
    skill: str
    status: StatusEnum
    created_at: str
    updated_at: str


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"message": "API running. Visit /dashboard for UI, /docs for API docs."}

@app.get("/debug")
def debug():
    html_path = os.path.join(BASE_DIR, "index.html")
    return {
        "BASE_DIR": BASE_DIR,
        "html_exists": os.path.exists(html_path),
        "db_file": DB_FILE,
        "db_exists": os.path.exists(DB_FILE),
    }

@app.get("/dashboard", response_class=HTMLResponse)
def serve_dashboard():
    html_path = os.path.join(BASE_DIR, "index.html")
    with open(html_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.post("/candidates", response_model=Candidate, status_code=201)
def create_candidate(payload: CandidateCreate):
    db = load_db()
    for c in db.values():
        if c["email"] == payload.email:
            raise HTTPException(status_code=409, detail="A candidate with this email already exists.")
    now = datetime.utcnow().isoformat()
    candidate = Candidate(
        id=str(uuid4()),
        name=payload.name,
        email=payload.email,
        skill=payload.skill,
        status=payload.status,
        created_at=now,
        updated_at=now,
    )
    db[candidate.id] = candidate.model_dump()
    save_db(db)
    return candidate

@app.get("/candidates", response_model=list[Candidate])
def get_candidates(status: Optional[StatusEnum] = Query(default=None)):
    db = load_db()
    candidates = [Candidate(**c) for c in db.values()]
    if status:
        candidates = [c for c in candidates if c.status == status]
    return candidates

@app.put("/candidates/{candidate_id}/status", response_model=Candidate)
def update_status(candidate_id: str, payload: StatusUpdate):
    db = load_db()
    if candidate_id not in db:
        raise HTTPException(status_code=404, detail="Candidate not found.")
    db[candidate_id]["status"] = payload.status
    db[candidate_id]["updated_at"] = datetime.utcnow().isoformat()
    save_db(db)
    return Candidate(**db[candidate_id])