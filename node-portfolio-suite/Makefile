SHELL := /bin/bash
DC := docker compose -f docker-compose.yml

.PHONY: help up down logs status restart clean config test local-up local-down local-status local-logs

help:
	@echo "Node Portfolio Suite commands:"
	@echo "  make up          - Build and start all services (Docker)"
	@echo "  make down        - Stop and remove services (Docker)"
	@echo "  make logs        - Follow logs (Docker)"
	@echo "  make status      - Show running services (Docker)"
	@echo "  make restart     - Restart stack (Docker)"
	@echo "  make clean       - Stop stack and remove volumes (Docker)"
	@echo "  make config      - Validate compose config"
	@echo "  make test        - Run smoke checks against Nginx routes"
	@echo "  make local-up    - Start services without Docker"
	@echo "  make local-down  - Stop local services"
	@echo "  make local-status- Check local service ports"
	@echo "  make local-logs  - Tail local logs"

up:
	$(DC) up -d --build
	@echo "Suite running on http://localhost:8080"

down:
	$(DC) down

logs:
	$(DC) logs -f --tail=120

status:
	$(DC) ps

restart: down up

clean:
	$(DC) down -v --remove-orphans

config:
	$(DC) config

test:
	./scripts/smoke-test.sh http://localhost:8080

local-up:
	./scripts/local-up.sh all

local-down:
	./scripts/local-down.sh

local-status:
	./scripts/local-status.sh

local-logs:
	./scripts/local-logs.sh all
