import os
import jwt

from datetime import datetime, timezone, timedelta

from conftest import createTestUser

"""
│       ├── test_auth.py
│       ├── test_posts.py
│       ├── test_reactions.py
│       ├── test_comments.py
│       ├── test_topics.py
│       └── test_persistence.py
"""

# ---------------------
# Auxiliary Functions
# ---------------------

def createPost(get_client, topic = "Politics", body = "String"):
    # Try - Except used in case that we've already created the user
    try:
        # 
        createTestUser(get_client)
    except AssertionError:
        pass

    # 
    login_response = get_client.post(
        "/auth/login",
        json = {
            "email": "testemailonly@gmail.com",
            "password": "string"
        }
    )

    token = login_response.json()["access_token"]

    response = get_client.post(
        "/posts",
        json={
            "body": body,
            "title": "string",
            "topics": [topic],
            "expires_at": "2100-12-11T04:57:40.381Z",
        },
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 201, response.text
    return response.json()

def login(get_client, email = "testemailonly@gmail.com"):
    # 
    login_response = get_client.post(
        "/auth/login",
        json = {
            "email": email,
            "password": "string"
        }
    )

    return login_response.json()["access_token"]

def postComment(get_client, post_id, token):
    response = get_client.post(
            f"/posts/{post_id}/comments",
            json = {"body" : "test comment here"},
            headers = {"Authorization": f"Bearer {token}"}
        )

    return response

def reactToPost(get_client, post_id, token, value):
    response = get_client.put(
            f"/posts/{post_id}/reaction",
            json = {
                "value": value
            },
            headers = {"Authorization": f"Bearer {token}"}
        )

    return response

# ---------------------
# Test Functions
# ---------------------

def test_auth_register(get_client):
    response = get_client.post(
        "/auth/register",
        json = {
            "email": "rpetru03@bbk.ac.co.uk",
            "password": "string"
        }
    )

    assert response.status_code == 201

    assert isinstance(response.json()["id"], int)
    assert isinstance(response.json()["email"], str)

def test_auth_login(get_client):
    # Creates the test user that we use throughout testing
    createTestUser(get_client)

    response = get_client.post(
        "/auth/login",
        json = {
            "email": "testemailonly@gmail.com",
            "password": "string"
        }
    )

    assert response.status_code == 200

    assert isinstance(response.json()["access_token"], str)
    assert isinstance(response.json()["token_type"], str)

def test_posts(get_client):
    # 
    createTestUser(get_client)
    # 
    token = login(get_client)

    response = get_client.post(
        "/posts",
        json = {
            "body": "string",
            "title": "string",
            "topics": [
                "Politics"
            ],
            "expires_at": "2100-12-11T04:57:40.381Z"
        },
        headers = {"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 201, response.json()

    assert response.json()["body"]   == "string"
    assert response.json()["title"]  == "string"
    assert response.json()["topics"] == ["Politics"]

def test_get_posts(get_client):
    # 
    createTestUser(get_client)
    #
    createPost(get_client)
    # 
    token = login(get_client)

    def testPosts(topic = None):
        params = {}

        if topic is not None:
            params["topic"] = topic

        response = get_client.get(
                "/posts",
                params  = params,
                headers = {"Authorization": f"Bearer {token}"}
                )

        return response

    def testResponse(response):
        assert response.status_code == 200, response.json()

        assert isinstance(response.json(), list)
        assert isinstance(response.json()[0]["body"], str)
        assert isinstance(response.json()[0]["title"], str)
        assert response.json()[0]["topics"] == ["Politics"]
        assert response.json()[0]["author_id"] == 1
    
    # Tests it without passing in the topic
    testResponse(testPosts())
    # Tests it by passing in the topic
    response = testPosts("Sport")
    assert response.status_code == 200
    assert response.json() == []
    # Invalid topic
    response = testPosts("InvalidTopic")
    assert response.status_code == 422
    assert response.json()["detail"] == "Invalid topic"

def test_get_posts_by_id(get_client):
    # 
    createTestUser(get_client)
    #
    jsonReturn = createPost(get_client)
    post_id = jsonReturn["id"]
    # 
    token = login(get_client)

    def testPosts():
        response = get_client.get(
                f"/posts/{post_id}",
                headers = {"Authorization": f"Bearer {token}"}
                )

        return response

    response = testPosts()

    assert response.status_code == 200, response.json()

    assert isinstance(response.json(), dict)
    assert isinstance(response.json()["body"], str)
    assert isinstance(response.json()["title"], str)
    assert response.json()["topics"] == ["Politics"]
    assert response.json()["author_id"] == 1

def test_get_posts_reaction(get_client):
    # Creates the second user that we have to login as to autheticate that we can react to other users posts
        # Ensuring that other users can only react to other people's posts and no their own
    createTestUser(get_client, "testemail1@gmail.com")

    post = createPost(get_client)
    post_id = post["id"]
    # Logs in to the default account
        # Which would raise a 403 error if reacting to its own post
    defaultToken = login(get_client)
    # Logs in with the new account account
    token = login(get_client, email="testemail1@gmail.com")

    for value, expected_likes, expected_dislikes in [
        ("like",    1, 0),
        ("like",    1, 0),  # Same user repeats the same reaction
        ("dislike", 0, 1),  # Same user replaces the previous reaction
    ]:
        response = reactToPost(get_client, post_id, token, value)
        assert response.status_code == 200, response.text

        counts = response.json()
        assert counts["likes"] == expected_likes
        assert counts["dislikes"] == expected_dislikes

    # We test that the owner of the post cant react to their own post
        # And more importantly, they wont change the reaciton values
    response = reactToPost(get_client, post_id, defaultToken, "like")
    assert response.status_code        == 403, response.text
    response = reactToPost(get_client, post_id, defaultToken, "dislike")
    assert response.status_code        == 403, response.text

    response = get_client.get(
            f"/posts/{post_id}",
            headers = {"Authorization": f"Bearer {token}"}
            )

    assert response.json()["likes"]    == 0
    assert response.json()["dislikes"] == 1

    # Confirm a separate request sees the saved replacement.
    response = get_client.get(
        f"/posts/{post_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200, response.text
    assert response.json()["likes"] == 0
    assert response.json()["dislikes"] == 1

    # Log in with the default account
    token = login(get_client)

    # Ensure that the same user can't like their own post
    response = reactToPost(get_client, post_id, token, value)
    assert response.status_code == 403

def test_post_posts_comments(get_client):
    # 
    createTestUser(get_client)
    #
    jsonReturn = createPost(get_client)
    post_id = jsonReturn["id"]
    # 
    token = login(get_client)

    def testPostComment(post_id):
        response = get_client.post(
                f"/posts/{post_id}/comments",
                json = {"body" : "test comment here"},
                headers = {"Authorization": f"Bearer {token}"}
            )

        return response

    def testResponse(response):
        assert response.status_code == 201, response.json()

        assert isinstance(response.json(), dict)
        assert list(response.json().keys()) == ["body", "id", "post_id", "author_id", "created_at"]

    testResponse(testPostComment(post_id))

def test_mostActive(get_client):
    # Creates the second user that we have to login as to autheticate that we can react to other users posts
        # Ensuring that other users can only react to other people's posts and no their own
    createTestUser(get_client, "testemail1@gmail.com")
    createPost(get_client, body="Inactive Politics post")

    active_post = createPost(get_client, body="Active Politics post")
    sport_post = createPost(get_client, topic="Sport")
    token = login(get_client, email="testemail1@gmail.com")

    comment = postComment(get_client, active_post["id"], token)
    assert comment.status_code == 201, comment.text

    reaction = reactToPost(get_client, active_post["id"], token, "like")
    assert reaction.status_code == 200, reaction.text

    def most_active(topic):
        response = get_client.get(
            f"/topics/{topic}/most-active",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200, response.text
        posts = response.json()
        assert isinstance(posts, list) and posts, response.text
        return posts[0]

    politics_winner = most_active("Politics")
    assert politics_winner["id"] == active_post["id"]
    assert politics_winner["likes"] == 1
    assert politics_winner["comments"][0]["body"] == "test comment here"

    sport_winner = most_active("Sport")
    assert sport_winner["id"] == sport_post["id"]
    assert sport_winner["comments"] == []

# ------------------------
# API Functionality Tests
# ------------------------

def test_duplicate_registration(get_client):
    # Creates the test user that we use throughout testing
    user = createTestUser(get_client)

    response = get_client.post(
        "/auth/register",
        json = {
            "email": user["email"],
            "password": "password"
        }
    )

    assert response.status_code == 409

def test_wrong_password(get_client):
    # Creates the test user that we use throughout testing
    createTestUser(get_client)

    response = get_client.post(
        "/auth/login",
        json = {
            "email": "testemailonly@gmail.com",
            "password": "wrongPassword"
        }
    )

    assert response.status_code == 401

def test_missing_token(get_client):
    response = get_client.get(
        "/posts"
        )

    assert response.status_code == 401

def test_invalid_token(get_client):
    response = get_client.get(
        "/posts",
        headers = {"Authorization": f"Bearer {'hip to be square'}"}
        )

    assert response.status_code == 401

def test_invalid_status(get_client):
    createTestUser(get_client)
    token = login(get_client)

    response = get_client.get(
        "/posts",
        params={"status": "Unknown"},
        headers={"Authorization": f"Bearer {token}"}
        )

    assert response.status_code == 422

def test_missing_post(get_client):
    createTestUser(get_client)
    token = login(get_client)

    response = get_client.get(
            f"/posts/{30000000000000}",
            headers = {"Authorization": f"Bearer {token}"}
            )

    assert response.status_code == 404

def test_empty_comment(get_client):
    # 
    createTestUser(get_client)
    #
    jsonReturn = createPost(get_client)
    post_id = jsonReturn["id"]
    # 
    token = login(get_client)

    response = get_client.post(
            f"/posts/{post_id}/comments",
            json = {"body" : ""},
            headers = {"Authorization": f"Bearer {token}"}
        )

    assert response.status_code == 422

def test_invalid_reaction(get_client):
    createTestUser(get_client)
    # Logs in with the new account account
    token = login(get_client)
    # Contains the post information
    post = createPost(get_client)
    post_id = post["id"]

    response = reactToPost(get_client, post_id, token, "Invalid reaction")

    assert response.status_code == 422

def test_expired_token(get_client):
    user = createTestUser(get_client)

    # Copy the data we want to place inside the token
    to_encode = {"sub": user["email"]}
    # Add an expiry time so the token is not valid forever
    expire = datetime.now(timezone.utc) - timedelta(hours=1)
    to_encode.update({"exp": expire})
    # Sign and return the JWT
        # We use the "environ" function since it will raise an error in case of the JWT not being there
    token = jwt.encode(to_encode, os.environ["JWT_SECRET"], algorithm = "HS256")
    
    login = {"access_token": token, "token_type": "bearer"}

    response = get_client.get(
        "/posts",
        headers = {"Authorization": f"Bearer {login['access_token']}"}
        )

    assert response.status_code == 401

    # Add an expiry time so the token is not valid forever
    expire = datetime.now(timezone.utc) + timedelta(hours=1)
    to_encode.update({"exp": expire})
    # Sign and return the JWT
        # We use the "environ" function since it will raise an error in case of the JWT not being there
    token = jwt.encode(to_encode, os.environ["JWT_SECRET"], algorithm = "HS256")
    
    login = {"access_token": token, "token_type": "bearer"}

    response = get_client.get(
        "/posts",
        headers = {"Authorization": f"Bearer {login['access_token']}"}
        )

    assert response.status_code == 200
