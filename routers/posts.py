import enum

from datetime import datetime, timezone

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException

from database import get_db
from security import getCurrentUser
from models import User, Topic, Post, PostTopic, Reaction, Comment
from schemas import PostCreate, PostResponse, CommentResponse, CommentCreate, ReactionCreate, ReactionResponse

router = APIRouter()

# -----------------------------------------------------------------------------------------------------------------------
#                                                           HELPER FUNCTIONS
# -----------------------------------------------------------------------------------------------------------------------

def retrieveTopicNames(db, post):
    retrievedTopics = (
        db.query(PostTopic)
        .filter(PostTopic.postID == post.id)
        .all()
    )

    # Extract the associated topic id
    topicIDs = [x.topicID for x in retrievedTopics]

    retrievedTopics = (
        db.query(Topic)
        .filter(Topic.id.in_(topicIDs))
        .all()
    )

    # Retrieve the actual topic names
    topicNames = [x.name for x in retrievedTopics]

    return topicNames

def returnReactions(db, post):
    reactions = (
        db.query(Reaction.reaction)
        .filter(post.id == Reaction.postID)
        .all()
    )

    votes = {"like"   : 0,
            "dislike" : 0
            }

    for x in reactions:
        votes[x[0].value] += 1

    return votes

def returnComments(db, post):
    comments = (
        db.query(Comment)
        .filter(post.id == Comment.postID)
        .all()
    )

    commentResponses = [
        CommentResponse(
            id         = comment.id,
            post_id    = comment.postID,
            author_id  = comment.userID,
            body       = comment.content,
            created_at = comment.creationTime.replace(tzinfo=timezone.utc) if comment.creationTime.tzinfo is None else comment.creationTime
        )
        for comment in comments
    ]

    return commentResponses

def returnPostTimezone(post):
    # Ensures that we get the post creation and expiration time, and add back the timezone information
        # This is because the SQLite may return dates without the timezone information
    creationTime   = post.creationTime
    expirationTime = post.expirationTime

    if creationTime.tzinfo is None:
        creationTime = creationTime.replace(tzinfo=timezone.utc)

    if expirationTime.tzinfo is None:
        expirationTime = expirationTime.replace(tzinfo=timezone.utc)

    return creationTime, expirationTime

# Function used to update the "most active post"
def updateMostActivePost(mostActivePost, db, post, like, dislike):
    mostActivePost["Post ID"]     = post.id
    mostActivePost["Author ID"]   = post.author
    mostActivePost["Title"]       = post.title
    mostActivePost["Body"]        = post.content
    mostActivePost["Topics"]      = retrieveTopicNames(db, post)
    mostActivePost["Created At"], mostActivePost["Expires At"] = returnPostTimezone(post)
    mostActivePost["Total Votes"] = like + dislike
    # By definition, the post has to be live for it to be eligible
    mostActivePost["Status"]      = "Live"
    mostActivePost["Likes"]       = like
    mostActivePost["Dislikes"]    = dislike
    mostActivePost["Comments"]    = returnComments(db, post)

    return mostActivePost

# -----------------------------------------------------------------------------------------------------------------------
#                                                           ROUTER FUNCTIONS
# -----------------------------------------------------------------------------------------------------------------------

# Function used to create the post endpoint of the app
@router.post("/posts", response_model = PostResponse, status_code = 201)
def post(postData    : PostCreate,
         currentUser : User = Depends(getCurrentUser),
         db          : Session = Depends(get_db)):

    # If condition used to check if the user has made it where the post is newer than the current time
        # AKA an invalid post time
    if postData.expires_at <= datetime.now(timezone.utc):
        raise HTTPException(status_code = 422, detail = "Invalid post date")

    topics = db.query(Topic).all()
    # Used to check what the valid topics of discussion are
    validTopics = [x.name for x in topics]

    for topic in postData.topics:
        # Condition is used to check that the topic that the user passed in is valid
            # If not, we raise an issue
        if topic not in validTopics:
            raise HTTPException(status_code=422, detail="Invalid topic")

    # Contains the creation and expiration times in standardized formats
    creationTime = datetime.now(timezone.utc)

    expirationTime = postData.expires_at
    expirationTime = expirationTime.astimezone(timezone.utc)
    # Creates the database object that will be inserted into the db
    db_post = Post(
        author         = currentUser.id,
        title          = postData.title,
        content        = postData.body,
        creationTime   = creationTime,
        expirationTime = expirationTime,
    )

    try:
        db.add(db_post)
        # Generate the primary key
        db.flush()

        for topic in topics:
            if topic.name in postData.topics:
                association = PostTopic(
                    postID  = db_post.id,
                    topicID = topic.id
                )

                db.add(association)

        response = PostResponse(
            id         = db_post.id,
            author_id  = db_post.author,
            title      = postData.title,
            body       = postData.body,
            topics     = [x.name for x in topics if x.name in postData.topics],
            created_at = creationTime,
            expires_at = expirationTime,
            status     = "Live" if expirationTime > datetime.now(timezone.utc) else "Expired",
            likes      = 0,
            dislikes   = 0,
            comments   = []
        )

        # Save the changes
        db.commit()

        return response

    except Exception:
        db.rollback()
        raise

# Function used to get the post that the user wnats to check
    # Returns ALL the posts, filtering the posts based off of Live status and Topic
@router.get("/posts", response_model = list[PostResponse], status_code = 200)
def getPosts(currentUser : User = Depends(getCurrentUser),
             db          : Session = Depends(get_db),
             topic       : str | None = None,
             status      : str | None = None):

    topics = db.query(Topic).all()

    if topic is not None and topic not in [x.name for x in topics]:
        raise HTTPException(status_code=422, detail="Invalid topic")

    if status is not None and status not in ["Live", "Expired"]:
        raise HTTPException(status_code=422, detail="Invalid status")
    
    # Used to return the posts to the user
    query = db.query(Post)

    if topic is not None:
        query = (
            query
            .join(PostTopic, Post.id == PostTopic.postID)
            .join(Topic, Topic.id == PostTopic.topicID)
            .filter(Topic.name == topic)
        )

    if status is not None:
        if status == "Expired":
            query = (
                query
                .filter(Post.expirationTime <= datetime.now(timezone.utc))
            )

        else:
            query = (
                query
                .filter(Post.expirationTime > datetime.now(timezone.utc))
            )

    # Execute the query
    executedQuery = query.all()
    # Contains all the posts returned to the user
    responses = []

    # For loop used to iterate over each post returned
    for post in executedQuery:
        #
        creationTime, expirationTime = returnPostTimezone(post)
        # 
        topicNames = retrieveTopicNames(db, post)
        # 
        votes = returnReactions(db, post)
        # 
        commentResponses = returnComments(db, post)

        response = PostResponse(
            id         = post.id,
            author_id  = post.author,
            title      = post.title,
            body       = post.content,
            topics     = topicNames,
            created_at = creationTime,
            expires_at = expirationTime,
            status     = "Live" if expirationTime > datetime.now(timezone.utc) else "Expired",
            likes      = votes["like"],
            dislikes   = votes["dislike"],
            comments   = commentResponses
        )

        responses.append(response)

    return responses

@router.get("/posts/{post_id}", response_model = PostResponse, status_code = 200)
def getPostByID(post_id     : int,
                currentUser : User = Depends(getCurrentUser),
                db          : Session = Depends(get_db)):
    # Used to check if there are posts to query
    post = (
        db.query(Post)
        .filter(Post.id == post_id)
        .first()
    )
    
    # Used to validate the post id that the user passed in
        # Ensuring that its a valid one
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    #
    creationTime, expirationTime = returnPostTimezone(post)
    # 
    topicNames = retrieveTopicNames(db, post)
    # 
    votes = returnReactions(db, post)
    # 
    commentResponses = returnComments(db, post)

    response = PostResponse(
        id         = post.id,
        author_id  = post.author,
        title      = post.title,
        body       = post.content,
        topics     = topicNames,
        created_at = creationTime,
        expires_at = expirationTime,
        status     = "Live" if expirationTime > datetime.now(timezone.utc) else "Expired",
        likes      = votes["like"],
        dislikes   = votes["dislike"],
        comments   = commentResponses
    )

    return response

@router.put("/posts/{post_id}/reaction", response_model = ReactionResponse, status_code = 200)
def putReaction(post_id     : int,
                userReaction: ReactionCreate,
                currentUser : User = Depends(getCurrentUser),
                db          : Session = Depends(get_db)):
    # Used to check if there are posts to query
    post = (
        db.query(Post)
        .filter(Post.id == post_id)
        .first()
    )

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    # If condition used to check if the user has made it where the post is newer than the current time
        # AKA an invalid post time
        # We ensure that we standardize the post's expiration time
    if returnPostTimezone(post)[1] <= datetime.now(timezone.utc):
        raise HTTPException(status_code = 409, detail = "Invalid post date")

    if post.author == currentUser.id:
        raise HTTPException(status_code = 403, detail = "Can't react to your same post")

    # Since the reaction is meant to be unique per each user, we have to check that they didn't react to the post already
    existingReaction = (
        db.query(Reaction)
        .filter(Reaction.postID == post_id)
        .filter(Reaction.userID == currentUser.id)
        .first()
    )

    if existingReaction is not None:
        existingReaction.reaction = userReaction.value

    else:
        newReaction  = Reaction(
            postID   = post_id,
            userID   = currentUser.id,
            reaction = userReaction.value
        )

        db.add(newReaction)

    db.flush()

    votes = returnReactions(db, post)

    response = ReactionResponse(
        likes    = votes["like"],
        dislikes = votes["dislike"]
    )

    db.commit()

    return response

@router.post("/posts/{post_id}/comments", response_model = CommentResponse, status_code = 201)
def postComment(post_id      : int,
                userComment : CommentCreate,
                currentUser : User = Depends(getCurrentUser),
                db          : Session = Depends(get_db)):
    # Used to check if there are posts to query
    post = (
        db.query(Post)
        .filter(Post.id == post_id)
        .first()
    )

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    # If condition used to check if the user has made it where the post is newer than the current time
        # AKA an invalid post time
        # We ensure that we standardize the post's expiration time
    if returnPostTimezone(post)[1] <= datetime.now(timezone.utc):
        raise HTTPException(status_code = 409, detail = "Invalid post date")

    creationTime = datetime.now(timezone.utc)

    newComment  = Comment(
        postID       = post_id,
        userID       = currentUser.id,
        creationTime = creationTime,
        content      = userComment.body
    )

    try:
        db.add(newComment)
        db.flush()

        response = CommentResponse(
            id         = newComment.id,
            post_id    = newComment.postID,
            author_id  = newComment.userID,
            body       = newComment.content,
            created_at = creationTime
        )

        db.commit()

        return response

    except Exception:
        db.rollback()
        raise

@router.get("/topics/{topic}/most-active", response_model = list[PostResponse], status_code = 200)
def getTopicMostActive(topic       : str,
                       currentUser : User = Depends(getCurrentUser),
                       db          : Session = Depends(get_db)):
    returnedTopic = (
        db.query(Topic)
        .filter(Topic.name == topic)
        .first()
    )

    if returnedTopic is None:
        raise HTTPException(status_code = 422, detail = "Invalid Post")

    returnedPostsByTopic = (
        db.query(Post)
        .join(PostTopic, Post.id == PostTopic.postID)
        .filter(PostTopic.topicID == returnedTopic.id)
        # Ensuring that we only get the LIVE posts
        .filter(Post.expirationTime > datetime.now(timezone.utc))
        .all()
    )

    if not returnedPostsByTopic:
        return []

    mostActivePost = {"Post ID"     : None,
                      "Author ID"   : None,
                      "Title"       : None,
                      "Body"        : None,
                      "Topics"      : None,
                      "Created At"  : None,
                      "Expires At"  : None,
                      "Total Votes" : None,
                      "Status"      : None,
                      "Likes"       : None,
                      "Dislikes"    : None,
                      "Comments"    : None,
                      }

    for post in returnedPostsByTopic:
        votes = returnReactions(db, post)
        like, dislike = votes["like"], votes["dislike"]
        totalVotes = votes["like"] + votes["dislike"]
        creationTime, _ = returnPostTimezone(post)

        if mostActivePost["Total Votes"] is None or mostActivePost["Total Votes"] < totalVotes:
            mostActivePost = updateMostActivePost(mostActivePost, db, post, like, dislike)

        elif mostActivePost["Total Votes"] == totalVotes:
            if mostActivePost["Created At"] < creationTime:
                mostActivePost = updateMostActivePost(mostActivePost, db, post, like, dislike)

            elif mostActivePost["Created At"] == creationTime and post.id < mostActivePost["Post ID"]:
                mostActivePost = updateMostActivePost(mostActivePost, db, post, like, dislike)

    response = PostResponse(
        id         = mostActivePost["Post ID"],
        author_id  = mostActivePost["Author ID"],
        title      = mostActivePost["Title"],
        body       = mostActivePost["Body"],
        topics     = mostActivePost["Topics"],
        created_at = mostActivePost["Created At"],
        expires_at = mostActivePost["Expires At"],
        status     = mostActivePost["Status"],
        likes      = mostActivePost["Likes"],
        dislikes   = mostActivePost["Dislikes"],
        comments   = mostActivePost["Comments"]
    )

    return [response]
