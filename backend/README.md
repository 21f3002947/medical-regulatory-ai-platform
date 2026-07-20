# Medical Regulatory AI Platform - Backend

## Overview

The backend is built with FastAPI, LangGraph, and Pydantic v2, following Clean Architecture principles with Evidence-first design.

## Project Structure

- **app/api/v1/** - API endpoints and route handlers
- **app/agents/** - AI agent implementations (supervisor, evidence, retrieval, authoring, quality, safety, reviewer, governance, integration)
- **app/workflows/** - LangGraph workflow definitions
- **app/tools/** - Tool definitions for agents
- **app/services/** - Business logic organized by epic
- **app/repositories/** - Data access layer
- **app/models/** - Pydantic models and database entities
- **app/schemas/** - Request/response schemas
- **app/db/** - Database configuration and migrations
- **app/integrations/** - External integrations (UMLS, Claude, Azure)
- **app/prompts/** - Prompt templates and management
- **app/core/** - Core utilities and shared functions
- **app/config/** - Configuration management
- **app/utils/** - Utility functions

## Development Standards

- **Framework:** FastAPI with async/await
- **Workflow Engine:** LangGraph
- **Validation:** Pydantic v2
- **Architecture:** Clean Architecture with Dependency Injection
- **Type Safety:** Full type hints

## Getting Started

Refer to the root README.md for setup instructions.
