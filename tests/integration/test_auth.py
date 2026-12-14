import os
import jwt
import time
import pytest

from datetime import datetime, timezone, timedelta

from conftest import createTestUser

# ---------------------
# Auxiliary Functions
# ---------------------

@pytest.fixture
def piazza_users(get_client):
    users = {}

    for name in ["Olga", "Nick", "Mary", "Nestor"]:
        email = f"{name.lower()}@example.com"

        user = createTestUser(get_client, email)
        token = login(get_client, email=email)

        users[name] = {
            "id": user["id"],
            "email": email,
            "token": token
        }

    return users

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

def piazzaUserCreatePost(get_client, token):
    # Creates the post
    response = get_client.post(
        "/posts",
        json={
            "body": "body",
            "title": "string",
            "topics": ["Tech"],
            "expires_at": "2100-12-11T04:57:40.381Z",
        },
        headers={"Authorization": f"Bearer {token}"},
    )

    return response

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

def postComment(get_client, post_id, token, comment = "test comment here"):
    response = get_client.post(
            f"/posts/{post_id}/comments",
            json = {"body" : comment},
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

def test_posts(get_client, piazza_users):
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

    # Writes the three tech posts
    response = get_client.post(
        "/posts",
        json = {
            "body": "string",
            "title": "Olga",
            "topics": [
                "Tech"
            ],
            "expires_at": "2100-12-11T04:57:40.381Z"
        },
        headers={
            "Authorization": f"Bearer {piazza_users["Olga"]["token"]}"
        }
    )

    assert response.status_code == 201, response.json()
    assert response.json()["comments"] == []
    assert response.json()["likes"]    == 0
    assert response.json()["dislikes"] == 0

    response = get_client.post(
        "/posts",
        json = {
            "body": "string",
            "title": "Nick",
            "topics": [
                "Tech"
            ],
            "expires_at": "2100-12-11T04:57:40.381Z"
        },
        headers={
            "Authorization": f"Bearer {piazza_users["Nick"]["token"]}"
        }
    )

    assert response.status_code == 201, response.json()
    assert response.json()["comments"] == []
    assert response.json()["likes"]    == 0
    assert response.json()["dislikes"] == 0

    response = get_client.post(
        "/posts",
        json = {
            "body": "string",
            "title": "Mary",
            "topics": [
                "Tech"
            ],
            "expires_at": "2100-12-11T04:57:40.381Z"
        },
        headers={
            "Authorization": f"Bearer {piazza_users["Mary"]["token"]}"
        }
    )

    assert response.status_code == 201, response.json()
    assert response.json()["comments"] == []
    assert response.json()["likes"]    == 0
    assert response.json()["dislikes"] == 0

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

def test_commentOnExpired(get_client, piazza_users):
    expires_at = datetime.now(timezone.utc) + timedelta(seconds=2)

    response = get_client.post(
        "/posts",
        json={
            "body": "Health discussion",
            "title": "Nestor Health Post",
            "topics": ["Health"],
            "expires_at": expires_at.isoformat()
        },
        headers={
            "Authorization": f"Bearer {piazza_users['Nestor']['token']}"
        }
    )

    assert response.status_code == 201, response.text

    post_id = response.json()["id"]

    # Wait until the post expires
    time.sleep(3)
    # Tests that we're not allowed to post comments to a post after its expired
    response = postComment(get_client, response.json()["id"], piazza_users["Nick"]["token"], comment = "Nick1")

    assert response.status_code == 409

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

# ------------------------
# Piazza Tests
# ------------------------

def test_multipleTopics(get_client, piazza_users):
    response = get_client.post(
        "/posts",
        json = {
            "body": "string",
            "title": "Two topics in one",
            "topics": [
                "Tech", "Politics"
            ],
            "expires_at": "2100-12-11T04:57:40.381Z"
        },
        headers={
            "Authorization": f"Bearer {piazza_users["Olga"]["token"]}"
        }
    )

    assert response.status_code == 201

def test_mostActiveWhenExpired(get_client, piazza_users):
    expires_at = datetime.now(timezone.utc) + timedelta(seconds=2)

    response = get_client.post(
        "/posts",
        json={
            "body": "Health discussion",
            "title": "Nestor Health Post",
            "topics": ["Health"],
            "expires_at": expires_at.isoformat()
        },
        headers={
            "Authorization": f"Bearer {piazza_users['Nestor']['token']}"
        }
    )

    time.sleep(3)

    response = get_client.get(
        f"/topics/{"Health"}/most-active",
        headers={"Authorization": f"Bearer {piazza_users['Nestor']['token']}"},
    )

    assert response.status_code == 200
    assert response.json() == []

def test_mostActiveTie(get_client, piazza_users):
    get_client.post(
        "/posts",
        json={
            "body": "Health discussion",
            "title": "Nestor Health Post",
            "topics": ["Health"],
            "expires_at": "2100-12-11T04:57:40.381Z"
        },
        headers={
            "Authorization": f"Bearer {piazza_users['Nestor']['token']}"
        }
    )

    get_client.post(
        "/posts",
        json={
            "body": "Health discussion",
            "title": "Nestor Health Post1",
            "topics": ["Health"],
            "expires_at": "2100-12-11T04:57:40.381Z"
        },
        headers={
            "Authorization": f"Bearer {piazza_users['Nestor']['token']}"
        }
    )

    response = get_client.get(
        f"/topics/{"Health"}/most-active",
        headers={"Authorization": f"Bearer {piazza_users['Nestor']['token']}"},
    )

    assert response.status_code == 200
    # Since the second post is newer, it will be the winner
    assert response.json()[0]["title"] == "Nestor Health Post1"

def test_olga_expired_token(get_client, piazza_users):
    response = get_client.post(
        "/posts",
        json = {
            "body": "string",
            "title": "Olga",
            "topics": [
                "Tech"
            ],
            "expires_at": "1900-12-11T04:57:40.381Z"
        },
        headers={
            "Authorization": f"Bearer {piazza_users["Olga"]["token"]}"
        }
    )

    assert response.status_code == 422

def test_nick_another_tech(get_client, piazza_users):
    response = get_client.post(
        "/posts",
        json = {
            "body": "string",
            "title": "Nick Tech 1",
            "topics": [
                "Tech"
            ],
            "expires_at": "2100-12-11T04:57:40.381Z"
        },
        headers={
            "Authorization": f"Bearer {piazza_users["Nick"]["token"]}"
        }
    )

    assert response.status_code == 201

    response1 = get_client.post(
        "/posts",
        json = {
            "body": "string",
            "title": "Nick Tech 2",
            "topics": [
                "Tech"
            ],
            "expires_at": "2100-12-11T04:57:40.381Z"
        },
        headers={
            "Authorization": f"Bearer {piazza_users["Nick"]["token"]}"
        }
    )

    assert response1.status_code == 201

def test_mary_another_tech(get_client, piazza_users):
    response = get_client.post(
        "/posts",
        json = {
            "body": "string",
            "title": "Nick Tech 1",
            "topics": [
                "Tech"
            ],
            "expires_at": "2100-12-11T04:57:40.381Z"
        },
        headers={
            "Authorization": f"Bearer {piazza_users["Mary"]["token"]}"
        }
    )

    assert response.status_code == 201

    response1 = get_client.post(
        "/posts",
        json = {
            "body": "string",
            "title": "Nick Tech 2",
            "topics": [
                "Tech"
            ],
            "expires_at": "2100-12-11T04:57:40.381Z"
        },
        headers={
            "Authorization": f"Bearer {piazza_users["Mary"]["token"]}"
        }
    )

    assert response1.status_code == 201

def test_returnTechPosts(get_client, piazza_users):
    # Creates the posts
    def create_posts(userToken):
        response = get_client.post(
            "/posts",
            json = {
                "body": "string",
                "title": "Mary",
                "topics": [
                    "Tech"
                ],
                "expires_at": "2100-12-11T04:57:40.381Z"
            },
            headers={
                "Authorization": f"Bearer {userToken}"
            }
        )

    for x in list(piazza_users.keys())[:3]:
        create_posts(piazza_users[x]["token"])

    response = get_client.get(
        "/posts",
        params  = {"topic" : "Tech"},
        headers = {"Authorization": f"Bearer {piazza_users["Olga"]["token"]}"}
        )

    for post in response.json():
        assert post["likes"] == 0
        assert post["dislikes"] == 0
        assert post["comments"] == []
        assert post["topics"] == ["Tech"]
        assert response.status_code == 200
        assert len(response.json()) == 3

    assert {post["author_id"] for post in response.json()} == {
        piazza_users[name]["id"]
        for name in ["Olga", "Nick", "Mary"]
    }

def test_nickmary_like_olga_post(get_client, piazza_users):
    # Creates the post
    response = get_client.post(
        "/posts",
        json={
            "body": "body",
            "title": "Mary Post",
            "topics": ["Tech"],
            "expires_at": "2100-12-11T04:57:40.381Z",
        },
        headers={"Authorization": f"Bearer {piazza_users['Mary']["token"]}"},
    )

    # Creates a competing tech post that we have to check against to ensure that the Mary Post post is more popular
    get_client.post(
        "/posts",
        json={
            "body": "comment1",
            "title": "Mary Post Nothing",
            "topics": ["Tech"],
            "expires_at": "2100-12-11T04:57:40.381Z",
        },
        headers={"Authorization": f"Bearer {piazza_users['Mary']["token"]}"},
    )

    reactToPost(get_client, response.json()["id"], piazza_users["Nick"]["token"], "like")
    response = reactToPost(get_client, response.json()["id"], piazza_users["Olga"]["token"], "like")

    assert response.json()["likes"] == 2

    # TC20
    response = get_client.get(
        f"/topics/Tech/most-active",
        headers={"Authorization": f"Bearer {piazza_users["Mary"]["token"]}"},
    )
    assert response.status_code == 200, response.text
    posts = response.json()

    assert len(posts)        == 1
    assert posts[0]["title"] == 'Mary Post'

def test_likeNick_dislikeMary(get_client, piazza_users):
    # Creates the post
    response1 = piazzaUserCreatePost(get_client, piazza_users["Nick"]["token"])
    response2 = piazzaUserCreatePost(get_client, piazza_users["Mary"]["token"])

    # Nestor likes nicks posts and dislikes mary - TC09
    response1 = reactToPost(get_client, response1.json()["id"], piazza_users["Nestor"]["token"], "like")
    reactToPost(get_client, response2.json()["id"], piazza_users["Nestor"]["token"], "dislike")
    # Nick and Olga like Mary’s post - TC08
    reactToPost(get_client, response2.json()["id"], piazza_users["Nick"]["token"], "like")
    reactionResponse = reactToPost(get_client, response2.json()["id"], piazza_users["Olga"]["token"], "like")

    assert response1.json()["likes"]    == 1
    assert response1.json()["dislikes"] == 0

    # TC10
    assert reactionResponse.json()["likes"]    == 2
    assert reactionResponse.json()["dislikes"] == 1

    # TC12
    postComment(get_client, response2.json()["id"], piazza_users["Olga"]["token"], comment = "olga1")
    postComment(get_client, response2.json()["id"], piazza_users["Olga"]["token"], comment = "olga2")
    postComment(get_client, response2.json()["id"], piazza_users["Nick"]["token"], comment = "Nick1")
    postComment(get_client, response2.json()["id"], piazza_users["Nick"]["token"], comment = "Nick1")

    response = get_client.get(
            f"/posts/{response2.json()["id"]}",
            headers = {"Authorization": f"Bearer {piazza_users["Olga"]["token"]}"}
            )

    # Check the comments are correctly associated to the post
    assert len(response.json()["comments"]) == 4
    # Check the reactions and comments are there - TC13
    assert response.json()["likes"]    == 2
    assert response.json()["dislikes"] == 1

    for x in response.json()["comments"]:
        assert x["body"] in ["olga1", "olga2", "Nick1", "Nick2"]

def test_mary_likesownpost(get_client, piazza_users):
    response = piazzaUserCreatePost(get_client, piazza_users["Mary"]["token"])
    response = reactToPost(get_client, response.json()["id"], piazza_users["Mary"]["token"], "like")

    # TC11
    assert response.status_code == 403

# TC14 15 16
def test_nestor_creates_health_post(get_client, piazza_users):
    response = get_client.post(
        "/posts",
        json={
            "body": "Health discussion",
            "title": "Nestor Health Post",
            "topics": ["Health"],
            "expires_at": "2100-12-11T04:57:40.381Z"
        },
        headers={
            "Authorization": f"Bearer {piazza_users['Nestor']['token']}"
        }
    )

    assert response.status_code == 201, response.text

    def getHealthPost(get_client):
        returnedHealthCheck = get_client.get(
            "/posts",
            params  = {"topic" : "Health"},
            headers = {"Authorization": f"Bearer {piazza_users["Nestor"]["token"]}"}
        )

        return returnedHealthCheck

    post = getHealthPost(get_client).json()[0]

    assert post["author_id"] == piazza_users["Nestor"]["id"]
    assert post["topics"]    == ["Health"]
    assert post["title"]     == "Nestor Health Post"
    assert post["likes"]     == 0
    assert post["dislikes"]  == 0
    assert post["comments"]  == []

    # TC16
    maryHealthResponse = postComment(get_client, post["id"], piazza_users["Mary"]["token"], comment = "Mary comments on health")

    assert maryHealthResponse.status_code == 201
    assert getHealthPost(get_client).json()[0]["comments"][0]["body"] == "Mary comments on health"

def test_mary_reacts_after_expiration(get_client, piazza_users):
    expires_at = datetime.now(timezone.utc) + timedelta(seconds=2)

    response = get_client.post(
        "/posts",
        json={
            "body": "Health discussion",
            "title": "Nestor Health Post",
            "topics": ["Health"],
            "expires_at": expires_at.isoformat()
        },
        headers={
            "Authorization": f"Bearer {piazza_users['Nestor']['token']}"
        }
    )

    reactToPost(get_client, response.json()["id"], piazza_users["Nick"]["token"], "like")
    postComment(get_client, response.json()["id"], piazza_users["Olga"]["token"], comment = "olga1")
    postComment(get_client, response.json()["id"], piazza_users["Nick"]["token"], comment = "Nick1")

    assert response.status_code == 201, response.text

    post_id = response.json()["id"]

    # Wait until the post expires
    time.sleep(3)

    # Mary attempts to react to the expired post
    response = reactToPost(
        get_client,
        post_id,
        piazza_users["Mary"]["token"],
        "like"
    )

    assert response.status_code == 409, response.text

    # TC18
    getResponse = get_client.get(
        f"/posts/{post_id}",
        headers = {"Authorization": f"Bearer {piazza_users["Mary"]["token"]}"}
    )

    assert getResponse.status_code == 200

    assert getResponse.json()["comments"][0]["body"] == "olga1"
    assert getResponse.json()["comments"][1]["body"] == "Nick1"

    assert getResponse.json()["likes"]    == 1
    assert getResponse.json()["dislikes"] == 0

def test_emptySports(get_client, piazza_users):
    response = get_client.post(
        "/posts",
        json={
            "body": "expired sport",
            "title": "Nestor Health Post",
            "topics": ["Sport"],
            "expires_at": "2100-12-11T04:57:40.381Z"
        },
        headers={
            "Authorization": f"Bearer {piazza_users['Nestor']['token']}"
        }
    )

    time.sleep(3)

    getResponse = get_client.get(
        f"/posts/",
        params = {"topic" : "Sport", "status" : "Expired"},
        headers = {"Authorization": f"Bearer {piazza_users["Mary"]["token"]}"}
    )

    assert getResponse.status_code == 200
    assert getResponse.json() == []
