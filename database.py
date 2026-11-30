import os

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Creates a SQLite database file called courseworkDatabase.db
    # We set a default value in the getenv so that in case we can't find the database, we have a failsafe
DATABASE_PATH = os.getenv("DATABASE", os.getcwd() + "/courseworkDatabase.db")
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

# Connection point between SQLAlchemy and the database.
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Used to enforce foreign keys
    # So that we don't accidentally create a post with a user which does not exist
@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")
    cursor.close()

# Creates the databse session
    # We ensure to make it so that we have to commit the changes ourselves (autcommit = False)
SessionLocal = sessionmaker(autocommit = False, 
                            autoflush  = False, 
                            bind       = engine,
                            )

class Base(DeclarativeBase):
    pass

def get_db():
    # Open a database session for one API request.
    db = SessionLocal()
    try:
        # yield gives the open session to the route function.
        yield db
    finally:
        # Always close the session after the request finishes.
        db.close()
