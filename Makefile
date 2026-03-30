.PHONY: up down api dashboard migrate seed

up:
	docker compose up -d

down:
	docker compose down

api:
	cd apps/api && uvicorn app.main:app --reload --port 8000

dashboard:
	cd apps/dashboard && npm run dev

migrate:
	cd apps/api && alembic upgrade head

seed:
	cd apps/api && python -m app.seeds.seed
