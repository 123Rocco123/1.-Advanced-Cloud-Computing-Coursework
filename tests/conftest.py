import pytest

from main import app
from models import Topic

from database import get_db, Base
from fastapi.testclient import TestClient

from sqlalchemy import create_engine, event
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker

@pytest.fixture(scope="function")
# Function used to return the client 
def get_client(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", 
                       "testing-only-secret-key-12345678901234567890"
                       )
    # Test engine used to test the end points without the need of having it where we add the information to the persistant database
        # Making it where we test the functionality only of the app
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    # Creates the databse session for testing purposes only
        # We ensure to make it so that we have to commit the changes ourselves (autcommit = False)
    TestingSessionLocal = sessionmaker(autocommit       = False, 
                                    expire_on_commit = True,
                                    autoflush        = False, 
                                    bind             = test_engine,
                                )

    # Used to enforce foreign keys
        # So that we don't accidentally create a post with a user which does not exist
        # Mimics the same functionality as the program server
    @event.listens_for(test_engine, "connect")
    def enable_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.close()

    def override_get_db():
        # Open a database session for one API request.
        db = TestingSessionLocal()
        try:
            # yield gives the open session to the route function.
            yield db
        finally:
            # Always close the session after the request finishes.
            db.close()

    Base.metadata.create_all(bind=test_engine)

    with TestingSessionLocal() as db:
        db.add(Topic(name = "Politics"))
        db.add(Topic(name = "Health"))
        db.add(Topic(name = "Sport"))
        db.add(Topic(name = "Tech"))
        # Add your topics here
        db.commit()

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    try:
        yield client

    finally:
        client.close()
        app.dependency_overrides.pop(get_db, None)
        test_engine.dispose()


# Function used to create a test user for us to login into
def createTestUser(client, email = "testemailonly@gmail.com", password = "string"):
    response = client.post(
        "/auth/register",
        json = {
            "email": email,
            "password": password
        }
    )

    assert response.status_code == 201

    return response.json()
