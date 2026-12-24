"""Tests de l'API complète : démarrage, comptes, offres et prédiction."""
from pathlib import Path

from backend.app import main
from backend.app.core.config import settings
from backend.app.database import database
from backend.app.routes import routes_predict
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


def sign_in(client) -> dict:
    client.post("/auth/register", json=ACCOUNT)
    login = client.post("/auth/login", json={k: ACCOUNT[k] for k in ("email", "password")})
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_predict_requires_an_account(client):
    offer = {"job_title": "Data Engineer", "description": "Python"}
    assert client.post("/predict/salary", json=offer).status_code in (401, 403)
    headers = {"Authorization": "Bearer faux"}
    assert client.post("/predict/salary", json=offer, headers=headers).status_code == 401


def test_predict_gives_its_mean_error(client, monkeypatch):
    estimate = {"salary": 120_000, "mean_error": 28_000, "reliable": False}
    monkeypatch.setattr(routes_predict, "predict_salary", lambda title, text: estimate)
    offer = {"job_title": "Data Engineer", "description": "Python"}
    data = client.post("/predict/salary", json=offer, headers=sign_in(client)).json()
    assert data["predicted_salary_usd"] == 120_000
    assert data["mean_error_usd"] == 28_000
    assert data["reliable"] is False
    assert data["skills_extracted"] == ["python"]


def test_password_longer_than_bcrypt_limit_is_rejected(client):
    long = {**ACCOUNT, "password": "é" * 40}
    assert client.post("/auth/register", json=long).status_code == 422
    client.post("/auth/register", json=ACCOUNT)
    login = client.post("/auth/login", json={"email": ACCOUNT["email"], "password": "é" * 40})
    assert login.status_code == 401


def test_page_size_is_limited(client):
    assert client.get("/jobs/", params={"limit": 1000}).status_code == 422
    assert client.get("/jobs/search/", params={"skill": "%"}).json() == []


def test_health_fails_without_database(client, monkeypatch):
    monkeypatch.setattr(main, "check_connection", lambda: False)
    assert client.get("/health").status_code == 503


def test_predict_without_model_returns_503(client, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "MODEL_PATH", str(tmp_path / "absent.pkl"))
    response = client.post(
        "/predict/salary",
        json={"job_title": "Data Engineer", "description": "Python"},
        headers=sign_in(client),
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
