# 1.-Advanced-Cloud-Computing-Coursework
# Piazza

Advanced Cloud Computing Coursework
Birkbeck, University of London
MSc Data Analytics and AI

## Project Overview

Piazza is a twitter clone for users to publish posts on topics regarding their interests

## Technology Stack

### Currently implemented
- Python
- FastAPI
- Uvicorn

### Planned
- Pydantic
- SQLAlchemy
- SQLite
- JWT Authentication
- pytest
- Docker
- Docker Hub
- Google Cloud Platform (GCP)
- Kubernetes (GKE)

## Prerequisites

- Python 3
- pip
- Git

## Installation

### Create a virtual environment

```bash
python3 -m venv .venv
```

### Activate the virtual environment

```bash
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install -r requirements.txt
```

## Running the Application

Run these commands from the project root with the virtual environment active.

### First-time setup

Generate a local JWT signing key. The key is saved in `.env` and reused
between runs. Running this command again preserves the existing file.

```bash
if [ ! -e .env ]; then
  (umask 077 && python -c 'import secrets; print("JWT_SECRET=" + secrets.token_hex(32))' > .env)
fi
```

### Start the API

```bash
source ./.env
export JWT_SECRET
python -m uvicorn main:app --reload
```

Open http://localhost:8000/docs to register a user and log in.
Use the returned access token to call the authenticated endpoints.

### Run the integration tests

From the project root, after completing the first-time setup:

```bash
source ./.env
export JWT_SECRET
python -m pytest -v
```

The integration tests use FastAPI's `TestClient`, so you can run them
without starting Uvicorn separately.

## API Documentation

- Swagger UI: http://localhost:8000/docs
- OpenAPI: http://localhost:8000/openapi.json

## Available Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /health | Application health check |

## Project Structure

[Document your actual files and directories.]

## Development Progress

- [x] Milestone 1: Initial project setup
- [ ] Milestone 2: Application development
- [ ] Milestone 3: Automated testing
- [ ] Milestone 4: Containerization
- [ ] Milestone 5: Kubernetes deployment

## Development Log

[Development log](development-log.md)

## References

https://github.com/warestack/cc/blob/main/class-1/lab/part-1.md?utm_source=chatgpt.com
