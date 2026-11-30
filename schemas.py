from models import Voting
from typing import Literal

from pydantic import Field, field_validator
from pydantic import BaseModel, EmailStr, AwareDatetime, ConfigDict

# Used to define the valid topics that the user can select
validTopics = Literal["Politics", "Health", "Sport", "Tech"]
# Used to define the valid statuses that the user can take
validStatus = Literal["Live", "Expired"]

class BaseUser(BaseModel):
    email    : EmailStr
    # Ensures that the password can't be empty
    password : str = Field(min_length = 1)

    # Function used to normalize the email
        # So that we don't have it where a user can create hundreds of the same emails by simply capitalizing one letter
    @field_validator("email")
    @classmethod
    def normalize(cls, value: str) -> str:
        normalized = value.strip().lower()

        return normalized

class UserCreate(BaseUser):
    pass


class UserLogin(BaseUser):
    pass

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id    : int
    email : EmailStr

class TokenResponse(BaseModel):
    access_token : str
    # Gives the user a default token of "bearer"
        # So that we don't have to assign it each time at the response
    token_type   : str = "bearer"

class bodyValidation(BaseModel):
    body       : str = Field(min_length=1)

    # Function used to validate the title and body
        # Ensuring that we have valid values and not just whitespace
    @field_validator("body")
    @classmethod
    def validateText(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Whitespace only is not allowed")

        return value.strip()

class PostCreate(bodyValidation):
    title      : str = Field(min_length=1)
    topics     : list[validTopics] = Field(min_length = 1)
    expires_at : AwareDatetime

    # Function used to validate the title and body
        # Ensuring that we have valid values and not just whitespace
    @field_validator("title")
    @classmethod
    def validateTitle(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Whitespace only is not allowed")

        return value.strip()

class CommentCreate(bodyValidation):
    pass

class CommentResponse(bodyValidation):
    id         : int
    post_id    : int
    author_id  : int
    created_at : AwareDatetime

class PostResponse(PostCreate):
    id : int
    author_id : int
    created_at : AwareDatetime
    status : validStatus
    likes : int = Field(ge=0)
    dislikes : int = Field(ge=0)
    comments : list[CommentResponse]

class ReactionCreate(BaseModel):
    value : Voting

class ReactionResponse(BaseModel):
    likes    : int = Field(ge=0)
    dislikes : int = Field(ge=0)
