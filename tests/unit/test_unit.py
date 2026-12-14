import unittest
from types import SimpleNamespace
from datetime import datetime, timezone, timedelta

from schemas import ReactionCreate
from routers.posts import getPosts, putReaction
from models import Post, User, Topic, PostTopic, Reaction, Voting

from unittest.mock import MagicMock

class testProgram(unittest.TestCase):
    def createPostAndDB(self, expirationTime):
        # Create a fake post
        post = Post(
            id = 1,
            author = 1,
            title = "Test post",
            content = "Test body",
            creationTime = datetime.now(timezone.utc) - timedelta(days=1),
            expirationTime = expirationTime
        )

        # Create a fake user
        user = User(id = 1)

        # Create a fake database
        db = MagicMock()

        return post, user, db

    # Queries the database
    def queryDB(self, db, post, user):
        # Queries without filters
        db.query.return_value.all.side_effect = [
            [Topic(id = 1, name = "Tech")],
            [post]
        ]

        # Queries with filters
        db.query.return_value.filter.return_value.all.side_effect = [
            [PostTopic(postID = 1, topicID = 1)],
            [Topic(id = 1, name = "Tech")],
            [],  # Reactions
            []   # Comments
        ]

        response = getPosts(
            currentUser = user,
            db = db
        )

        return response

    def testExpiration(self):
        # Live
        post, user, db = self.createPostAndDB(datetime.now(timezone.utc) + timedelta(days=199))
        # Expired
        post1, user1, db1 = self.createPostAndDB(datetime.now(timezone.utc) + timedelta(microseconds=1))

        response = self.queryDB(db, post, user)

        assert response[0].body   == "Test body"
        assert response[0].status == "Live"

        response = self.queryDB(db1, post1, user1)

        assert response[0].body   == "Test body"
        assert response[0].status == "Expired"

    def testReactionTransitions(self):
        post, user, db = self.createPostAndDB(datetime.now(timezone.utc) + timedelta(days=1))

        user = User(id=2)

        # Configure the post query
        postQuery = (
            db.query(Post)
            .filter(Post.id == post.id)
        )

        # Returns the first post query
        postQuery.first.return_value = post

        # Create an existing reaction
        reaction = Reaction(
            id=1,
            postID=post.id,
            userID=user.id,
            reaction=Voting.like
        )

        # Configure the existing reaction query
        reactionQuery = (
            db.query(Reaction)
            .filter(Reaction.postID == post.id)
            .filter(Reaction.userID == user.id)
        )

        # Returns the first exiting reaction
        reactionQuery.first.return_value = reaction

        # Configure the reaction counting query
        countQuery = (
            db.query(Reaction.reaction)
            .filter(Reaction.postID == post.id)
        )

        countQuery.all.side_effect = lambda: [
            (reaction.reaction,)
        ]

        # Execute the actual application function
        response = putReaction(
            post_id=post.id,
            userReaction=ReactionCreate(value="dislike"),
            currentUser=user,
            db=db
        )

        assert response.likes == 0
        assert response.dislikes == 1

        assert reaction.reaction == Voting.dislike

        # Verify that no duplicate reaction was created
        db.add.assert_not_called()