# backend/app/routes/routes_predict.py
from fastapi import APIRouter, Depends, HTTPException

from ..schemas.models_schema import SalaryPredictRequest, SalaryPredictResponse
from ..services.predictor import extract_skills, predict_salary
from .routes_auth import get_current_user

router = APIRouter(prefix="/predict", tags=["Prediction"], dependencies=[Depends(get_current_user)])


@router.post("/salary", response_model=SalaryPredictResponse)
def predict(request: SalaryPredictRequest):
    try:
        estimate = predict_salary(request.job_title, request.description)
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=str(e)) from e

    skills = extract_skills(request.job_title + " " + request.description)

    return SalaryPredictResponse(
        job_title=request.job_title,
        predicted_salary_usd=estimate["salary"],
        mean_error_usd=estimate["mean_error"],
        reliable=estimate["reliable"],
        skills_extracted=skills,
    )