from datetime import datetime, timezone

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException

from models import User, Topic, Post, PostTopic
from database import get_db
from security import getCurrentUser
from schemas import PostCreate, PostResponse, ReactionCreate, ReactionResponse

router = APIRouter()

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
