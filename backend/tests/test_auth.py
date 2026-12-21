def test_register_returns_201_and_hides_password(client):
    response = client.post("/auth/register", json={"email": "it@test.com", "password": "password123"})
    assert response.status_code == 201
    assert "password" not in response.json()
    assert "hashed_password" not in response.json()

def test_register_duplicate_email_returns_409(client):
    payload = {"email": "it@test.com", "password": "password123"}
    client.post("/auth/register", json=payload)
    response = client.post("/auth/register", json=payload)
    assert response.status_code == 409
