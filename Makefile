.PHONY: dev test lint migrate frontend backend

dev:
	docker compose up --build

backend:
	cd backend && uvicorn app.main:app --reload

frontend:
	cd frontend && npm run dev

test:
	cd backend && pytest

lint:
	cd backend && ruff check . && black --check .
	cd frontend && npm run lint && npm run typecheck

migrate:
	cd backend && alembic upgrade head
