# E-Commerce API — FastAPI Practice Project

A hands-on E-commerce backend built with **FastAPI** and **Pydantic v2** to practice, implement, and master modern Python API development concepts.

---

## Learning Roadmap & Features

### 1. FastAPI Fundamentals
- [ ] Path operations (`GET`, `POST`, `PUT`, `DELETE`)
- [ ] Request and response models
- [ ] Dependency injection
- [ ] Middleware
- [ ] API lifecycle management (`lifespan` events)

### 2. Pydantic v2
- [ ] Model validation
- [ ] Field and model validators (`@field_validator`, `@model_validator`)
- [ ] Serialization
- [ ] Computed fields (`@computed_field`)
- [ ] Strict input handling (`model_config = ConfigDict(extra="forbid")`)

### 3. Async & Streaming
- [ ] Async endpoints
- [ ] Concurrency basics (`asyncio`)
- [ ] Server-Sent Events (SSE)
- [ ] `StreamingResponse` for incremental LLM output

### 4. Security *(Planned / To Practice)*
- [ ] JWT authentication
- [ ] OAuth2 flows
- [ ] Role-based authorization
- [ ] Rate limiting
- [ ] Tenant isolation
- [ ] Safe file upload handling

### 5. Production API Design
- [ ] Structured error handling
- [ ] Consistent response schemas
- [ ] API versioning (e.g., `/api/v1/`)
- [ ] Request timeouts
- [ ] Logging and monitoring
- [ ] Retries and request cancellation

---

## Tech Stack
- **Framework:** FastAPI
- **Validation:** Pydantic v2
- **Package Manager:** `uv`

## Getting Started

1. **Install dependencies:**
   ```bash
   uv sync