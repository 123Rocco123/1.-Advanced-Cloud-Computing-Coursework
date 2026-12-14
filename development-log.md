# Piazza - Development Log

Advanced Cloud Computing Coursework
Birkbeck, University of London

## Milestone 1 - Initial Project Setup

### Date
29 November 2026

### Work Completed
- GitHub repo created containing all necessary files for inital creation.
- Python Virtual Environment craeated
  - Contains all dependencies for the program as written in the requirements.txt
- Confirmation of dependencies installed
- Confirmation of creation of requirements.txt
- FastAPI application initialized.
- GET /health endpoint implemented.
- Swagger UI successfully accessed.
- OpenAPI specification successfully accessed.
- Health endpoint verified through HTTP requests.
- Completion of initial README.md

### Verification Results

| Endpoint | Result |
|----------|--------|
| /health | 200 OK |
| /docs | 200 OK |
| /openapi.json | 200 OK |

### Technical Decisions
- The technical decision to use a virtual environment for the program instead of making use of global dependencies is so that we can explicitly determine the version of the dependencies.
  - Specifically, we make sure to instal the versions of the dependencies which grant us all the required functionallity while correctly cooperating with the other depenedencies of the program.
- The decision to implement the health check is to ensure that the program is correctly running with "uvicorn"
- Currently, the program consists of the nothing more than the readme, requirements.txt, development log, and the main script.
  - In the main script, we contain a simple FastAPI script where we define the home ("/") and the health ("/health") endpoints.
  - Ensuring that we can test the endpoints as mentioned in the coursework specification. 

### Problems Encountered
No problems encountered

### Sources
- Birkbeck Advanced Cloud Computing Lab 1 was used to remined me of the commands and scripts required for initial setup.

### AI Assistance
- Tool: ChatGPT
- Date: 29 November 2026
- Purpose: Assignment clarification, development
  planning, conceptual explanation of health
  endpoints and interpretation of Uvicorn logs.
- Affected areas: Initial project setup and 
  documentation guidance.

---

## Milestone 2 - Application Development

### Date
29 November 2026 - 4 December 2026

### Work Completed

#### Database Configuration
- Configured SQLite using SQLAlchemy.
- Configured the database path using environment variables.
- Implemented database session management using SessionLocal.
- Enabled SQLite foreign key constraints.
- Implemented automatic database table creation.
- Implemented automatic seeding of the four discussion topics:
  - Politics
  - Health
  - Sport
  - Tech

#### Database Models
- Implemented the User model.
- Implemented the Post model.
- Implemented the Topic model.
- Implemented the PostTopic association model.
- Implemented the Comment model.
- Implemented the Reaction model.
- Implemented foreign key constraints.
- Implemented a composite primary key for PostTopic.
- Implemented a uniqueness constraint preventing users
  from having multiple reactions on the same post.

#### Pydantic Schemas
- Implemented user registration and login schemas.
- Implemented public user and access token response schemas.
- Implemented post creation and response schemas.
- Implemented comment creation and response schemas.
- Implemented reaction creation and response schemas.
- Implemented email normalization.
- Implemented whitespace validation for titles and bodies.
- Restricted permitted topics and post statuses.
- Enforced timezone-aware expiration timestamps.
- Enforced non-negative reaction counts.

#### Authentication and Authorization
- Implemented password hashing using Argon2.
- Implemented password verification.
- Implemented POST /auth/register.
- Implemented POST /auth/login.
- Implemented duplicate email prevention.
- Implemented JWT generation using HS256.
- Configured a 60-minute access token lifetime.
- Configured the JWT secret through an environment variable.
- Implemented JWT signature and expiration verification.
- Implemented the getCurrentUser authentication dependency.
- Implemented HTTP 401 responses for authentication failures.
- Implemented a temporary GET /profile/me endpoint to
  verify authentication functionality.

#### Post Creation
- Implemented the POST /posts endpoint.
- Integrated the posts router into the FastAPI application.
- Restricted post creation to authenticated users.
- Implemented expiration date validation.
- Implemented topic validation against the database.
- Standardized creation and expiration timestamps to UTC.
- Implemented automatic post ID generation using db.flush().
- Implemented associations between posts and topics.
- Implemented transaction commit and rollback.
- Implemented dynamic post status calculation.
- Implemented PostResponse construction and validation
  before committing the transaction.

### Verification Results

#### Authentication

| Endpoint | Test | Result |
|----------|------|--------|
| POST /auth/register | Valid registration | 201 Created |
| POST /auth/login | Valid credentials | 200 OK |
| GET /profile/me | Missing JWT | 401 Unauthorized |
| GET /profile/me | Valid JWT | 200 OK |

#### Post Creation

| Endpoint | Test | Result |
|----------|------|--------|
| POST /posts | Valid post | 201 Created |
| POST /posts | Expired timestamp | 422 Unprocessable Content |
| POST /posts | Invalid parameters | 422 Unprocessable Content |
| POST /posts | Authentication failure | 401 Unauthorized |

#### Database Verification

| Table | Verification | Result |
|-------|--------------|--------|
| Post | Post successfully persisted | Passed |
| Post | Primary key generated | Passed |
| Post | Author ID stored | Passed |
| Post | Creation timestamp stored | Passed |
| Post | Expiration timestamp stored | Passed |
| PostTopic | Association successfully persisted | Passed |

Database verification was performed using:

    SELECT * FROM post;
    SELECT * FROM posttopic;

#### Outstanding Verification
- Duplicate email registration.
- Incorrect login credentials.
- Expired and modified JWTs.
- Posts containing multiple topics.
- Posts containing duplicate topics.
- Expiration timestamps containing non-UTC timezone offsets.
- Transaction rollback following database failures.

### Technical Decisions

- Composite Primary Keys:
  The use of the composite key in the PostTopic table was used to avoid duplicates. The reason being that, we would not be able to associate more than one post to more thasn one topic.
  This is necessary so that we avoid having an issue where one post gets associated to multiple topics, making discovery of the post by topic impossible.

- Argon2:
  Due to safety measures, not wanting to potentially expose the plain string password, the use of a hash was adopted so that in case there is a leak, no password will be revealed. 

- JWT Authentication:
  [Explain stateless authentication and its relevance
  to cloud computing.]

- Environment Variables:
  [Explain why authentication secrets should be separated
  from the application source code.]

- APIRouter:
  [Explain the separation of authentication and post
  management into different Python modules.]

- UTC Timestamps:
  We normalize the timestamps with the utc timezone so that we can check if a post is expired no matter from where in the world it's created from.

- Database Transactions:
  [Explain the use of db.flush(), db.commit() and
  db.rollback(), and why the post and its topic
  associations are committed together.]

- Response Validation:
  [Explain why the PostResponse object is constructed
  before committing the transaction.]

### Problems Encountered

#### Database Schema Incompatibility

Error:
    sqlite3.OperationalError:
    no such column: user.hashedPassword

Cause:
- The existing SQLite database schema was incompatible
  with the updated SQLAlchemy User model.

Resolution:
- [Document how the database schema was updated.]

#### Missing JWT Environment Variable

Error:
    KeyError: 'JWT_SECRET'

Cause:
- The JWT_SECRET environment variable was unavailable
  to the FastAPI application.

Resolution:
- Configured JWT_SECRET in the terminal environment
  before launching Uvicorn.

#### Authentication Failure Following Login

Error:
    401 Unauthorized

Cause:
- Swagger UI was not including the JWT in subsequent
  protected requests.

Resolution:
- Retrieved the access token from the login response.
- Configured bearer authentication using the Swagger
  Authorize button.

#### Incorrect Router Registration

Error:
    AttributeError: 'function' object has no
    attribute '_contains_router'

Cause:
- An endpoint function was passed to include_router()
  instead of the APIRouter object.

Resolution:
- Registered the posts router rather than the
  individual post function.

#### Issues Identified During Code Review

- Timezone-aware and timezone-naive datetime comparisons.
- Incorrect foreign key references.
- Incorrect PostTopic association attributes.
- Missing inherited Pydantic response fields.
- Incorrect topic name extraction from Python strings.
- Potential transaction inconsistency caused by
  validating the response after committing.

[Explain how these issues were corrected and what
was learned from them.]

### Sources

- Birkbeck Advanced Cloud Computing Coursework:
  https://github.com/warestack/cc/tree/main/assignment

- Week 3 - Database Integration:
  https://github.com/warestack/cc/blob/main/class-3/lab/part-2.md

- Week 4 - Authentication:
  https://github.com/warestack/cc/blob/main/class-4/lab/part-2.md

- Week 4 - Protected Endpoints:
  https://github.com/warestack/cc/blob/main/class-4/lab/part-3.md

### AI Assistance

- Tool: ChatGPT
- Dates: 29 November 2026 - 4 December 2026
- Purpose:
  - Assignment clarification
  - Development planning
  - Conceptual explanations of SQLAlchemy and Pydantic
  - Explanation of password hashing and JWT authentication
  - Unrelated worked examples demonstrating API development
  - Debugging guidance

### Remaining Tasks

- [x] Database configuration.
- [x] Database models.
- [x] Pydantic schemas.
- [x] User registration.
- [x] User login.
- [x] JWT authentication.
- [x] POST /posts.
- [ ] GET /posts.
- [ ] GET /posts/{post_id}.
- [ ] PUT /posts/{post_id}/reaction.
- [ ] POST /posts/{post_id}/comments.
- [ ] GET /topics/{topic}/most-active.
- [ ] Complete expiration management.
- [ ] Complete application verification.

## Milestone 2.1 - Application Development

### Verification Results

#### Authentication

| Endpoint | Test | Result |
|----------|------|--------|
| GET /posts | Valid posts | 200 Created |
| GET /posts/{post_id} | Valid post | 200 Created |
| PUT /posts/{post_id}/reaction | Valid response | 200 Created |
| POST /posts/{post_id}/comments | Valid response | 201 Returned |
| GET /topics/{topic}/most-active | Valid response | 200 Created |

### Remaining Tasks

- [x] GET /posts.
- [x] GET /posts/{post_id}.
- [x] PUT /posts/{post_id}/reaction.
- [x] POST /posts/{post_id}/comments.
- [x] GET /topics/{topic}/most-active.
- [x] Complete expiration management.
- [x] Complete application verification.

## Milestone 3 - Automated Testing

### Date
12 December 2026

### Verification Results

Automated testing included and created according to specifications stipulated in the coursework assignment. 

#### Authentication

Compared against the AC01 - AC20 ensuring that all criterias were met.
Compared against the suggested unit test specification in the course work assignment page.

All test passed 100% without any errors or issues

#### Difficulties

Persistant debugging issues regarding the formatting of the requests, most prevelant in unittest file.

#### Resources

AI help with understanding issues and diagnosing issues for automated tests.

---

## Milestone 4 - Containerization

### Date
13 December 2026

### Verification Results

Screenshots taken and included in technical report regarding the creation of the dockerfile and the docker ignore file. 

#### Authentication

Docker successfully uploaded to the Docker Hub and Docker Desktop, and succesfully pulled to the Virtal Machine on Google Cloud.

#### Difficulties

Main issues regarding the basic formatting and seldom used commands

#### Resources

Google for diagnosing and step by step guide on how to dockerise program.
AI for explaining concepts

---

## Milestone 5 - Kubernetes Deployment

### Date
13 December 2026

### Verification Results

Screenshots taken and included in technical report regarding the deployment of kubernetes with docker

#### Difficulties

Main issues regarding the basic formatting and seldom used commands

#### Resources

Google for diagnosing and step by step guide on how to dockerise program.
AI for explaining concepts
