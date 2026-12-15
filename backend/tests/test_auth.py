from tests.conftest import API, PASSWORD, login, make_user


def test_me_returns_role(client, admin_headers):
    response = client.get(f"{API}/auth/me", headers=admin_headers)
    assert response.status_code == 200
    assert response.json()["role"] == "admin"


def test_wrong_password_is_rejected(client):
    make_user("admin@test.local", "admin")
    response = client.post(
        f"{API}/auth/login", data={"username": "admin@test.local", "password": "wrong-password"}
    )
    assert response.status_code == 401


def test_unknown_email_gives_same_error(client):
    response = client.post(
        f"{API}/auth/login", data={"username": "nobody@test.local", "password": PASSWORD}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def test_no_token_is_rejected(client):
    assert client.get(f"{API}/patients").status_code == 401


def test_refresh_rotates_and_reuse_revokes_everything(client):
    make_user("admin@test.local", "admin")
    first = login(client, "admin@test.local")["refresh_token"]

    response = client.post(f"{API}/auth/refresh", json={"refresh_token": first})
    assert response.status_code == 200
    second = response.json()["refresh_token"]

    # Reusing the old token is refused...
    assert client.post(f"{API}/auth/refresh", json={"refresh_token": first}).status_code == 401
    # ...and it revokes the newer token too (possible theft).
    assert client.post(f"{API}/auth/refresh", json={"refresh_token": second}).status_code == 401


def test_logout_revokes_refresh_token(client):
    make_user("admin@test.local", "admin")
    token = login(client, "admin@test.local")["refresh_token"]
    assert client.post(f"{API}/auth/logout", json={"refresh_token": token}).status_code == 204
    assert client.post(f"{API}/auth/refresh", json={"refresh_token": token}).status_code == 401