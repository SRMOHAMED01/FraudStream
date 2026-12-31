.PHONY: up demo seed down test test-stream benchmark
up:
	docker compose -f infra/compose.yml up -d --build

demo: up
	docker compose -f infra/compose.yml run --rm generator --count 100 --seed 42

seed:
	docker compose -f infra/compose.yml run --rm generator --count 100 --seed 42

down:
	docker compose -f infra/compose.yml down

test:
	python -m pytest -q
	mvn -B -f flink-jobs/pom.xml test

test-stream:
	python -m pytest -q tests/e2e --run-live

benchmark:
	python -m benchmarks.capacity --count 500
