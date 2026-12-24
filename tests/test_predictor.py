# tests/test_predictor.py
from backend.app.core.config import settings
from backend.app.services.predictor import extract_skills, predict_salary, train_model

CSV = """Job Title,Salary Estimate,Job Description
Data Scientist,$120K-$140K (Glassdoor est.),python machine learning statistics
Senior Data Scientist,$150K-$170K (Glassdoor est.),python deep learning leadership
Data Analyst,$60K-$80K (Glassdoor est.),sql excel reporting
Junior Data Analyst,$50K-$60K (Glassdoor est.),excel reporting
"""


def test_train_then_predict(monkeypatch, tmp_path):
    data = tmp_path / "jobs.csv"
    data.write_text(CSV, encoding="utf-8")
    monkeypatch.setattr(settings, "RAW_DATA_PATH", str(data))
    monkeypatch.setattr(settings, "MODEL_PATH", str(tmp_path / "models" / "salary.pkl"))

    assert set(train_model()) == {"mae", "r2"}
    senior = predict_salary("Senior Data Scientist", "python deep learning")
    junior = predict_salary("Junior Data Analyst", "excel reporting")
    assert senior > junior


def test_extract_skills_matches_whole_words():
    assert extract_skills("Python and SQL required") == ["python", "sql"]
    assert "java" not in extract_skills("JavaScript only")
