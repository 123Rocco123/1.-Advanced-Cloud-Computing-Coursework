# Class Imports
import os
import jwt
import models

from database import get_db
from pwdlib import PasswordHash
from datetime import datetime, timezone, timedelta

from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException
from jwt.exceptions import InvalidTokenError
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

password_context = PasswordHash.recommended()

def hashPassword(password : str) -> str:
    # Convert a plain password into a secure hash.
    return password_context.hash(password)

def verifyPassword(plainPassowrd : str, hashedPassword : str) -> bool:
    return password_context.verify(plainPassowrd, hashedPassword)

# Function used to create the access token for a user to log in
    # Data parameter is used to determine the person's credentials for logging in
def createAccessToken(data: dict):
    # Copy the data we want to place inside the token
    to_encode = data.copy()

    # Add an expiry time so the token is not valid forever
    expire = datetime.now(timezone.utc) + timedelta(minutes = 60)
    to_encode.update({"exp": expire})

    # Sign and return the JWT
        # We use the "environ" function since it will raise an error in case of the JWT not being there
    return jwt.encode(to_encode, os.environ["JWT_SECRET"], algorithm = "HS256")

# HTTPBearer tells FastAPI to expect an Authorization: Bearer <token> header.
bearer_scheme = HTTPBearer(auto_error=False)

# Function used to get the current user that's logged in
def getCurrentUser(credentials : HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
                   db          : Session = Depends(get_db)):
    # If condition used to check if we're passing in credentials
        # If we're not, then we raise a 401 error
    if credentials is None:
        raise HTTPException(status_code = 401, detail = "Not Authenticated", headers={"WWW-Authenticate": "Bearer"})

    # Extract the token value from the Authorization header
    token = credentials.credentials

    try:
        # Decode and verify the JWT.
        payload = jwt.decode(
            token, os.environ["JWT_SECRET"], algorithms=["HS256"],
            options={"require": ["exp", "sub"]}
        )

        # We stored the user's email in the token subject.
        email = payload.get("sub")

        if not isinstance(email, str) or not email:
            raise HTTPException(status_code=401, detail="Invalid token", headers={"WWW-Authenticate": "Bearer"})

    except InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token", headers={"WWW-Authenticate": "Bearer"})

    # Find the user represented by the token.
    user = db.query(models.User).filter(models.User.email == email).first()

    if user is None:
        raise HTTPException(status_code=401, detail="User not found", headers={"WWW-Authenticate": "Bearer"})

    return user
