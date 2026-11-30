import models
# Import FastAPI, the framework we use to build the API.
from fastapi import FastAPI
from database import SessionLocal, engine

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

# Create all tables defined in the models script
models.Base.metadata.create_all(bind=engine)

# Politics, Health, Sport and Tech

db = SessionLocal()

try:    
    topics = [
        models.Topic(name = "Politics"),
        models.Topic(name = "Health"),
        models.Topic(name = "Sport"),
        models.Topic(name = "Tech"),
    ]

    for topic in topics:
        # We first check in the topic table to see if there are already the topics
            # If there are then we don't add them, avoiding duplicates
        existingTopic = (
            db.query(models.Topic)
            .filter(models.Topic.name == topic.name)
            .first()
        )

        if existingTopic is None:
            db.add(topic)

    db.commit()

    print("Database created and topics added.")

except Exception as e:
    db.rollback()

    raise e

finally:
    # Always close the session when the database work is finished.
    db.close()
