"""Estimation du salaire d'une offre, et compétences citées dans son texte."""
import logging
import re
from functools import lru_cache
from pathlib import Path

import joblib
from sklearn.dummy import DummyRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold, cross_validate
from sklearn.pipeline import Pipeline

from ..core.config import settings
from .ingestion import load_and_clean

logger = logging.getLogger("hrpulse.model")

KNOWN_SKILLS = [
    "python", "machine learning", "computer science", "data science",
    "statistics", "sql", "analytics", "mathematics", "java",
    "data analysis", "data mining", "data analytics", "statistical analysis",
    "scala", "c++", "deep learning", "software development", "big data",
    "quantitative", "predictive modeling", "statistical modeling",
    "business intelligence", "applied mathematics", "software engineering",
    "programming languages", "regression", "neural networks",
    "natural language processing", "data engineering", "sas", "cloud",
    "clustering", "artificial intelligence", "data modeling", "etl",
    "data visualization", "optimization", "r programming", "spark", "tensorflow",
    "pytorch", "docker", "kubernetes", "azure", "aws", "gcp",
    "nlp", "computer vision", "mlops", "devops", "git",
    "pandas", "numpy", "scikit-learn", "tableau", "power bi",
]
MAX_SKILLS = 10
PLIS = 5


def extract_skills(text: str) -> list[str]:
    text = text.lower()
    # (?<!\w) et (?!\w) plutôt que \b, qui ne reconnaît pas « c++ »
    found = [s for s in KNOWN_SKILLS if re.search(rf"(?<!\w){re.escape(s)}(?!\w)", text)]
    return found[:MAX_SKILLS]


def _pipeline() -> Pipeline:
    return Pipeline([("tfidf", TfidfVectorizer(max_features=500)), ("ridge", Ridge())])


def _evaluate(model, X, y, groups) -> dict:
    """Erreur sur des offres jamais vues, en moyenne sur les plis."""
    folds = GroupKFold(min(PLIS, groups.nunique()), shuffle=True, random_state=0)
    scores = cross_validate(
        model, X, y, groups=groups, cv=folds, scoring=("neg_mean_absolute_error", "r2")
    )
    return {
        "mae": round(-scores["test_neg_mean_absolute_error"].mean()),
        "r2": round(scores["test_r2"].mean(), 3),
    }


def train_model() -> dict:
    """Mesure le modèle par validation croisée, puis l'entraîne sur toutes les offres.

    Une même annonce peut être publiée plusieurs fois : ses copies restent dans le
    même pli, sinon le modèle serait testé sur un texte qu'il connaît déjà.
    """
    df = load_and_clean().dropna(subset=["salary_avg"])
    X = df["job_title_clean"] + " " + df["description_clean"]
    y = df["salary_avg"]

    metrics = {
        "offers": len(df),
        "model": _evaluate(_pipeline(), X, y, df["description_clean"]),
        "median_baseline": _evaluate(DummyRegressor(strategy="median"), X, y, df["description_clean"]),
    }
    path = Path(settings.MODEL_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": _pipeline().fit(X, y), "metrics": metrics}, path)
    logger.info("Modèle enregistré : %s", metrics)
    return metrics


@lru_cache(maxsize=1)
def _load(path: str, modified: int) -> dict:
    return joblib.load(path)


def predict_salary(job_title: str, description: str) -> dict:
    """Salaire estimé, avec l'erreur moyenne mesurée du modèle."""
    path = Path(settings.MODEL_PATH)
    if not path.exists():
        raise FileNotFoundError("Modèle introuvable. Lancez d'abord : python main.py train")
    # La date du fichier fait partie de la clé : un nouvel entraînement est pris en compte
    saved = _load(str(path), path.stat().st_mtime_ns)
    metrics = saved["metrics"]
    return {
        "salary": round(float(saved["model"].predict([f"{job_title} {description}"])[0])),
        "mean_error": metrics["model"]["mae"],
        "reliable": metrics["model"]["mae"] < metrics["median_baseline"]["mae"],
    }
