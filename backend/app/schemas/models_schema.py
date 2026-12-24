# backend/app/schemas/models_schema.py
from pydantic import BaseModel, Field


class JobResponse(BaseModel):
    id: int
    job_title: str
    skills_extracted: list[str]


class SalaryPredictRequest(BaseModel):
    job_title: str = Field(..., min_length=1, max_length=255, examples=["Data Scientist"])
    description: str = Field(..., max_length=20_000, examples=["Python machine learning Azure"])


class SalaryPredictResponse(BaseModel):
    job_title: str
    predicted_salary_usd: float
    mean_error_usd: float = Field(..., description="Erreur moyenne sur des offres jamais vues")
    reliable: bool = Field(..., description="Faux si le modèle ne bat pas le salaire médian")
    skills_extracted: list[str] = []