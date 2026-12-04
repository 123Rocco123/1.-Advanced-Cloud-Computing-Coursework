from fastapi import APIRouter, Depends

import models
from security import getCurrentUser

router = APIRouter()

@router.get("/me")
def get_profile(current_user: models.User = Depends(getCurrentUser)):
    # This function only runs if get_current_user returns a valid user.
    return {
        "id": current_user.id,
        "email": current_user.email
    }