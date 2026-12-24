# backend/app/routes/routes_jobs.py
import json
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database.database import get_db
from ..schemas.models_schema import JobResponse
from ..services import db_service

router = APIRouter(prefix="/jobs", tags=["Jobs"])

Skip = Annotated[int, Query(ge=0)]
Limit = Annotated[int, Query(ge=1, le=100)]


def job_to_response(job) -> JobResponse:
    return JobResponse(
        id=job.id,
        job_title=job.job_title,
        skills_extracted=json.loads(job.skills_extracted),
    )


@router.get("/", response_model=list[JobResponse])
def list_jobs(skip: Skip = 0, limit: Limit = 50, db: Session = Depends(get_db)):
    return [job_to_response(j) for j in db_service.get_all_jobs(db, skip, limit)]


@router.get("/search/", response_model=list[JobResponse])
def search_by_skill(
    skill: Annotated[str, Query(min_length=1, max_length=100)],
    limit: Limit = 50,
    db: Session = Depends(get_db),
):
    return [job_to_response(j) for j in db_service.search_jobs_by_skill(db, skill, limit)]


@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db_service.get_job_by_id(db, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job introuvable")
    return job_to_response(job)