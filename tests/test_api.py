"""Tests de l'API complète : démarrage, comptes, offres et prédiction."""
from pathlib import Path

from backend.app.core.config import settings
from backend.app.database import database
from backend.app.services.db_service import insert_job

ACCOUNT = {"email": "test@example.com", "username": "testeur", "password": "motdepasse123"}


def test_api_starts_and_reaches_database(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"api": "ok", "database": "connected"}


def test_register_login_and_me(client):
    assert client.post("/auth/register", json=ACCOUNT).status_code == 201
    login = client.post(
        "/auth/login",
        json={"email": ACCOUNT["email"], "password": ACCOUNT["password"]},
    )
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    me = client.get("/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == ACCOUNT["email"]


def test_login_rejects_wrong_password(client):
    client.post("/auth/register", json=ACCOUNT)
    response = client.post(
        "/auth/login", json={"email": ACCOUNT["email"], "password": "mauvais-mot"}
    )
    assert response.status_code == 401


def test_register_rejects_duplicate_email(client):
    client.post("/auth/register", json=ACCOUNT)
    response = client.post("/auth/register", json={**ACCOUNT, "username": "autre"})
    assert response.status_code == 409


def test_jobs_are_listed_searched_and_read(client):
    with database.SessionLocal() as db:
        job_id = insert_job(db, "Data Engineer", ["Python", "SQL"]).id
        insert_job(db, "Designer", ["Figma"])

    assert len(client.get("/jobs/").json()) == 2
    found = client.get("/jobs/search/", params={"skill": "python"}).json()
    assert [job["job_title"] for job in found] == ["Data Engineer"]
    assert client.get(f"/jobs/{job_id}").json()["skills_extracted"] == ["Python", "SQL"]
    assert client.get("/jobs/9999").status_code == 404


def test_predict_without_model_returns_503(client, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "MODEL_PATH", str(tmp_path / "absent.pkl"))
    response = client.post(
        "/predict/salary", json={"job_title": "Data Engineer", "description": "Python"}
    )
    assert response.status_code == 503


def test_seed_skills_are_json():
    """GET /jobs lit skills_extracted en JSON : init.sql doit respecter ce format."""
    import json
    import re

    sql = (Path(__file__).parents[1] / "init.sql").read_text(encoding="utf-8")
    seeds = re.findall(r"\('[^']+',\s*'([^']+)'\)", sql)
    assert seeds
    assert all(isinstance(json.loads(skills), list) for skills in seeds)
