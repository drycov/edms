.PHONY: up down logs migrate bootstrap escalations dispatch-integrations revision test lint format

up:
	docker compose up --build

down:
	docker compose down

logs:
	docker compose logs -f api

migrate:
	docker compose run --rm api uv run alembic upgrade head

bootstrap:
	docker compose run --rm api uv run python -m app.workers.bootstrap

escalations:
	docker compose run --rm api uv run python -m app.workers.escalations

dispatch-integrations:
	docker compose run --rm api uv run python -m app.workers.integration_dispatcher

revision:
	docker compose run --rm api uv run alembic revision --autogenerate -m "$(m)"

test:
	uv run pytest

lint:
	uv run ruff check app alembic
	uv run mypy app

format:
	uv run ruff format app alembic
	uv run ruff check --fix app alembic
