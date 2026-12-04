import models
import schemas

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import APIRouter, Depends, HTTPException

from database import get_db
from security import createAccessToken, hashPassword, verifyPassword

router = APIRouter()

# Function used to define the registration of the user
    # Ensuring that they can register with the /register endpoint of the website
@router.post("/register", response_model=schemas.UserResponse, status_code=201)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # Check used to see if the email has already been used or not
    existing_user = db.query(models.User).filter(models.User.email == user.email).first()

    # In case of the user exisitng, then we raise an exception disallowing duplicates
    if existing_user is not None:
        raise HTTPException(status_code=409, detail="Email already registered")

    # Create a database user
        # With the password is hashed before it is stored
    db_user = models.User(
        email = user.email,
        hashedPassword = hashPassword(user.password)
    )

    # Save the new user and reload it so the generated ID is available
    db.add(db_user)

    try:
        db.commit()

    except IntegrityError:
        db.rollback()
        
        raise HTTPException(status_code=409, detail="Email already registered")
    
    db.refresh(db_user)
    
    return db_user

# Function used to login in the user at the login endpoint
@router.post("/login", response_model=schemas.TokenResponse)
def login(user_login: schemas.UserLogin, db: Session = Depends(get_db)):
    # Find the user by email.
    user = db.query(models.User).filter(models.User.email == user_login.email).first()

    if user is None:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    # Compare the submitted password with the stored hash.
    if not verifyPassword(user_login.password, user.hashedPassword):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    # Put the user's email in the token subject.
    token = createAccessToken({"sub": user.email})
    return {"access_token": token, "token_type": "bearer"}
