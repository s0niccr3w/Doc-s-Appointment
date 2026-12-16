import jwt

from tests.conftest import register_and_login


def test_register_and_login_returns_token_and_user(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "pat@test.com", "password": "Secret@123", "name": "Pat", "role": "Patient"},
    )
    assert response.status_code == 201
    assert response.json() == {"message": "User registered successfully"}

    response = client.post("/api/auth/login", json={"email": "pat@test.com", "password": "Secret@123"})
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"token", "user"}
    assert body["user"] == {"id": body["user"]["id"], "email": "pat@test.com", "name": "Pat", "role": "Patient"}

    claims = jwt.decode(body["token"], options={"verify_signature": False})
    assert claims["role"] == "Patient"
    assert claims["nameid"] == str(body["user"]["id"])
    assert claims["unique_name"] == "Pat"
    assert claims["iss"] == "DocsAppointmentAPI" and claims["aud"] == "DocsAppointmentApp"


def test_duplicate_email_is_conflict(client):
    register_and_login(client, "Patient")
    response = client.post(
        "/api/auth/register",
        json={"email": "patient@test.com", "password": "abc", "name": "X", "role": "Patient"},
    )
    assert response.status_code == 409
    assert response.json()["error"] == "Email already exists"
    assert "timestamp" in response.json()


def test_invalid_role_is_bad_request(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "a@b.com", "password": "abc", "name": "X", "role": "Nurse"},
    )
    assert response.status_code == 400
    assert response.json()["error"] == "Invalid role. Must be Patient, Doctor, or Admin"


def test_dto_validation_returns_problem_details(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "not-an-email", "password": "ab", "name": "", "role": "Patient"},
    )
    assert response.status_code == 400
    body = response.json()
    assert body["title"] == "One or more validation errors occurred."
    assert {"email", "password", "name"} <= set(body["errors"])


def test_wrong_password_is_unauthorized(client):
    register_and_login(client, "Patient")
    response = client.post("/api/auth/login", json={"email": "patient@test.com", "password": "nope"})
    assert response.status_code == 401
    assert response.json()["error"] == "Invalid email or password"


def test_missing_token_is_401_and_wrong_role_is_403(client):
    response = client.get("/api/patient/my-requests")
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    assert response.content == b""

    response = client.get("/api/patient/my-requests", headers={"Authorization": "Bearer garbage"})
    assert response.status_code == 401

    doctor = register_and_login(client, "Doctor")
    response = client.get("/api/patient/my-requests", headers=doctor["headers"])
    assert response.status_code == 403
    assert response.content == b""


def test_cors_allows_angular_dev_server(client):
    response = client.options(
        "/api/auth/login",
        headers={"Origin": "http://localhost:4200", "Access-Control-Request-Method": "POST"},
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:4200"
