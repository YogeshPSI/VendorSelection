# AI-Powered Vendor Selection Platform

A production-ready API for analyzing vendors using Python, FastAPI, PostgreSQL, and LLM Orchestration following Clean Architecture principles.

## Features

- **Natural Language Querying**: Interact with the system through a `/chat` endpoint using natural language.
- **LLM Agent Orchestrator**: Understands user intent, selects appropriate tools, and formats natural language responses.
- **Tool Registry**: Maps robust API actions directly to LLM tools.
- **ML Scoring Service**: Analyzes vendor metrics and produces a comprehensive risk and recommendation score.
- **RESTful API**: Standard robust endpoints for integration.
- **Clean Architecture**: Separation of concerns using Repositories, Services, Agents, and API layers.
- **Dockerized**: Fully containerized with PostgreSQL using `docker-compose`.

## Setup Instructions

1. **Clone/Navigate** to this directory.
2. **Environment Variables**: Create a `.env` file in the root based on `.env.example` (or configure API Keys for LLM).

```bash
OPENAI_API_KEY=your_key_here
```

3. **Run with Docker Compose**:

```bash
docker-compose up --build
```

This will automatically:
- Start PostgreSQL.
- Run Alembic database migrations.
- Start the FastAPI backend on `http://localhost:8000`.

## Architecture Overview

- `app/api/`: FastAPI REST endpoints and routing.
- `app/agents/`: LLM Agent, tool execution, and Orchestrator.
- `app/core/`: Application configurations and settings.
- `app/database/`: Database session management.
- `app/llm/`: Abstracted LLM Providers (OpenAI, Mock).
- `app/ml/`: Mock ML Scoring functionality for business analysis.
- `app/models/`: SQLAlchemy ORM definitions.
- `app/repositories/`: Data access layer handling database queries.
- `app/schemas/`: Pydantic V2 definitions for API and Agent communication.

## Example Flow

Request:
```json
POST /api/v1/chat
{
    "message": "Find vendors from Delhi with high revenue."
}
```

Response:
```json
{
    "query": "Find vendors from Delhi with high revenue.",
    "vendors_found": 1,
    "results": [...enriched vendor data...],
    "summary": "Vendor XYZ is a preferred vendor with a score of 0.85..."
}
```

## Running Tests

To run the Pytest suite (requires `pytest` and `pytest-asyncio`):

```bash
pytest tests/
```
