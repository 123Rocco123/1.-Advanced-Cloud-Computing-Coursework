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

```bash
python -m uvicorn main:app --reload
```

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
