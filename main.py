# Import FastAPI, the framework we use to build the API.
from fastapi import FastAPI

# Create the FastAPI application object.
# Uvicorn will run this object.
app = FastAPI()

# This endpoint runs when the browser opens http://127.0.0.1:8000/
@app.get("/")
def home():
    # Returning a dictionary sends JSON back to the browser.
    return {"message": "Hello world!"}


# This endpoint runs when the browser opens http://127.0.0.1:8000/health
@app.get("/health")
def health():
    return {"status" : "ok"}
