# Enterprise DMS

Backend-first skeleton for a long-lived enterprise DMS/ECM platform.

## Included

- FastAPI with versioned `/api/v1` routes and OpenAPI.
- SQLAlchemy 2 async models, repository layer, Unit of Work.
- PostgreSQL schema with UUID keys, JSONB metadata, indexes, soft delete fields, optimistic locking.
- JWT authentication, refresh-token rotation, RBAC primitives, user and department management.
- Documents CRUD with audit records for critical changes.
- Document file upload with SHA-256 checksum, MinIO storage metadata, and signed URLs.
- PostgreSQL full-text document search with metadata, status, type, department, category, and tag filters.
- Workflow template/start MVP and approval action MVP.
- Workflow stages create approval tasks and in-app notifications.
- SLA escalation worker for overdue tasks.
- Dashboard summary endpoint for operational UI counters.
- Webhook subscriptions and transactional integration outbox with retryable dispatcher.
- Append-only audit log model.
- NATS event bus adapter, MinIO storage adapter, Prometheus metrics endpoint.
- Docker Compose for API, PostgreSQL, Redis, NATS JetStream, MinIO, Nginx, Prometheus, Grafana.

## Quick Start

```bash
cp .env.example .env
docker compose up --build
```

Run migrations:

```bash
docker compose run --rm api uv run alembic upgrade head
docker compose run --rm api uv run python -m app.workers.bootstrap
```

Open:

- API: <http://localhost:8000>
- Swagger: <http://localhost:8000/docs>
- Nginx proxy: <http://localhost:8080>
- MinIO console: <http://localhost:9001>
- Prometheus: <http://localhost:9090>
- Grafana: <http://localhost:3000>

Run SLA escalation once:

```bash
docker compose run --rm api uv run python -m app.workers.escalations
```

Dispatch integration outbox once:

```bash
docker compose run --rm api uv run python -m app.workers.integration_dispatcher
```

Search documents:

```bash
curl "http://localhost:8000/api/v1/search/documents?q=contract&status=ON_APPROVAL&tags=legal"
```

## Architecture

The backend follows Clean Architecture boundaries:

- `domain`: enterprise concepts and events.
- `application`: DTOs, use-case services, workflow engine primitives.
- `infrastructure`: persistence, repositories, storage, messaging, auth adapters, observability.
- `api`: transport layer only, with thin routers and dependency wiring.
- `core`: settings, security, logging, exceptions, middleware.

## Roadmap

1. Seed bootstrap admin and refresh-token/session tracking.
2. Add scheduled execution for escalation worker through cron/Celery/NATS jobs.
3. Add antivirus/OCR jobs around uploaded files.
4. Add Elasticsearch/OpenSearch adapter behind the search service.
5. Add frontend workspace with React, Vite, TanStack Query, shadcn/ui.

## Integration Outbox

Admin users can register webhook subscriptions:

```bash
curl -X POST "http://localhost:8000/api/v1/integrations/webhooks" \
  -H "authorization: Bearer $TOKEN" \
  -H "content-type: application/json" \
  -d '{"name":"ERP","target_url":"https://erp.example.com/dms/events","event_types":["document.approved"],"secret":"shared-secret"}'
```

Publish an integration event:

```bash
curl -X POST "http://localhost:8000/api/v1/integrations/events" \
  -H "authorization: Bearer $TOKEN" \
  -H "content-type: application/json" \
  -d '{"event_type":"document.approved","payload":{"document_id":"..."},"headers":{}}'
```

## Workflow Template Example

```json
{
  "name": "Contract approval",
  "code": "contract_approval",
  "definition": {
    "initial_state": "legal",
    "stages": [
      {
        "key": "legal",
        "title": "Legal approval",
        "assignee_ids": ["00000000-0000-0000-0000-000000000001"],
        "sla_hours": 24
      },
      {
        "key": "finance",
        "title": "Finance approval",
        "assignee_context_key": "finance_approvers",
        "sla_hours": 48
      }
    ],
    "transitions": [
      { "from": "legal", "action": "approve", "to": "finance" },
      { "from": "finance", "action": "approve", "to": "approved" }
    ]
  }
}
```
