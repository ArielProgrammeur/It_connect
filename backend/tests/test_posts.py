from app.models import Comment, Like


def create_post(client, headers, title="Test Post", content="This is a test post."):
    return client.post("/posts", json={"title": title, "content": content}, headers=headers)

def test_create_post_without_token_returns_401(client):
    response = client.post("/posts", json={"title": "T", "content": "C"})
    assert response.status_code == 401

def test_create_post_returns_201(client, make_user):
    headers = make_user("it@test.com")
    response = create_post(client, headers)
    assert response.status_code == 201
    assert response.json()["title"] == "Test Post"
    assert response.json()["content"] == "This is a test post."

def test_delete_post_of_another_user_returns_403(client, make_user):
    owner = make_user("owner@test.com")
    other = make_user("other@test.com")
    post_id = create_post(client, owner).json()["id"]

    response = client.delete(f"/posts/{post_id}", headers=other)

    assert response.status_code == 403

def test_delete_post_removes_its_comments_and_likes(client, make_user, db_session):
    headers = make_user("it@test.com")
    post_id = create_post(client, headers).json()["id"]
    assert client.post(f"/posts/{post_id}/comments", json={"content": "Hello"}, headers=headers).status_code == 201
    assert client.post(f"/posts/{post_id}/likes", headers=headers).status_code == 201
    assert db_session.query(Comment).filter(Comment.post_id == post_id).count() == 1
    assert db_session.query(Like).filter(Like.post_id == post_id).count() == 1

    response = client.delete(f"/posts/{post_id}", headers=headers)

    assert response.status_code == 204
    assert db_session.query(Comment).filter(Comment.post_id == post_id).count() == 0
    assert db_session.query(Like).filter(Like.post_id == post_id).count() == 0

def test_list_posts_returns_newest_first(client, make_user):
    headers = make_user("a@test.com")
    create_post(client, headers, title="first")
    create_post(client, headers, title="second")

    response = client.get("/posts")

    assert response.status_code == 200
    assert [post["title"] for post in response.json()] == ["second", "first"]
