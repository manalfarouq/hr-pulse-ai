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

    metrics = train_model()
    assert metrics["offers"] == 4
    senior = predict_salary("Senior Data Scientist", "python deep learning")
    junior = predict_salary("Junior Data Analyst", "excel reporting")
    assert senior["salary"] > junior["salary"]
    assert senior["mean_error"] == metrics["model"]["mae"]


def test_duplicated_offers_do_not_improve_the_score(monkeypatch, tmp_path):
    """Des copies d'annonces ne doivent pas se retrouver des deux côtés du test."""
    header, *offers = CSV.splitlines()
    monkeypatch.setattr(settings, "MODEL_PATH", str(tmp_path / "salary.pkl"))
    scores = []
    for copies in (1, 5):
        data = tmp_path / f"jobs{copies}.csv"
        data.write_text("\n".join([header, *offers * copies]), encoding="utf-8")
        monkeypatch.setattr(settings, "RAW_DATA_PATH", str(data))
        scores.append(train_model()["model"]["mae"])
    # Copies réparties au hasard dans les plis : l'erreur tomberait près de zéro
    assert scores[1] > scores[0] * 0.5


def test_new_training_replaces_the_loaded_model(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "MODEL_PATH", str(tmp_path / "salary.pkl"))
    data = tmp_path / "jobs.csv"
    monkeypatch.setattr(settings, "RAW_DATA_PATH", str(data))
    data.write_text(CSV, encoding="utf-8")
    train_model()
    before = predict_salary("Data Analyst", "sql")["salary"]
    data.write_text(CSV.replace("$50K-$60K", "$150K-$160K"), encoding="utf-8")
    train_model()
    assert predict_salary("Data Analyst", "sql")["salary"] > before


def test_extract_skills_matches_whole_words():
    assert extract_skills("Python and SQL required") == ["python", "sql"]
    assert "java" not in extract_skills("JavaScript only")
    assert extract_skills("C++, Docker.") == ["c++", "docker"]
