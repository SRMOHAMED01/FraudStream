.PHONY: help up-core down migrate
help:
	@echo "up-core migrate seed deploy-flink smoke unit integration benchmark down"
up-core:
	docker compose -f infra/compose.yml up -d
migrate:
	psql "$$POSTGRES_DSN" -f db/migrations/001_serving.sql
down:
	docker compose -f infra/compose.yml down
