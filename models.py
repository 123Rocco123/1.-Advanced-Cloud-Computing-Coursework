import enum

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum
from sqlalchemy import UniqueConstraint

from database import Base

class Post(Base):
    # Creates the posts table to the database
    __tablename__ = "post"

    # id is the primary key. SQLite will generate it automatically.
    id       = Column(Integer, primary_key = True, index = True)
    # Column contains the id of the author
        # Foreign key from another table containing the registered users
    author   = Column(Integer, ForeignKey("user.id"), nullable = False)

    title    = Column(String, nullable = False)
    # Content variable used to contain the post information of the user
    content  = Column(String, nullable = False)

    creationTime   = Column(DateTime, nullable = False)
    expirationTime = Column(DateTime, nullable = False)

# Creates the table used to contain the registered users
class User(Base):
    __tablename__ = "user"

    id             = Column(Integer, primary_key = True, index = True)

    email          = Column(String, nullable = False, unique = True)
    hashedPassword = Column(String, nullable = False)

# Creates the table used to contain the topics of discussion that the users want to speak about
class Topic(Base):
    __tablename__ = "topic"

    id   = Column(Integer, primary_key = True, index = True)

    name = Column(String, nullable = False, unique = True)

# Creates the composite table of posts and topic
    # Creating a table where we store each post with its associated topic
class PostTopic(Base):
    __tablename__ = "posttopic"

    postID  = Column(Integer, ForeignKey("post.id"), primary_key = True)
    topicID = Column(Integer, ForeignKey("topic.id"), primary_key = True)

# Creates the comments table used to store the comments for each post
class Comment(Base):
    __tablename__ = "comment"

    id           = Column(Integer, primary_key = True, index = True)
    postID       = Column(Integer, ForeignKey("post.id"), nullable = False)
    userID       = Column(Integer, ForeignKey("user.id"), nullable = False)

    creationTime = Column(DateTime, nullable = False)
    content      = Column(String, nullable = False)

# Class used for the upvotes for the posts
class Voting(enum.Enum):
    like    = "like"
    dislike = "dislike"

# Creates the "reaction" table
    # This is where we contain the reactions to the different posts
class Reaction(Base):
    __tablename__ = "reaction"

    __table_args__ = (
        UniqueConstraint("postID", "userID", name='post_user'),
    )

    id       = Column(Integer, primary_key = True, index = True)
    postID   = Column(Integer, ForeignKey("post.id"), nullable = False)
    userID   = Column(Integer, ForeignKey("user.id"), nullable = False)

    reaction = Column(Enum(Voting), nullable = False)
