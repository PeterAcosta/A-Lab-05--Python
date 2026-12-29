.PHONY: help init bake app up down ps logs rebuild nginx_test nginx_reload check createsuperuser exec_backup

help: ## Show available commands
	@awk -F ':.*## ' '/^[a-z_]+:.*## / {printf "  %-18s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

init: ## Create the local environment and HTTPS certificates once
	@sh scripts/init.sh

bake: init ## Build and start the full local stack
	docker compose up --build --wait

app: ## Start Django only, behind an existing proxy (requires .env)
	docker compose up --build --wait my-02-django

up: ## Start the existing local stack
	docker compose up --wait

down: ## Stop the stack and keep the volumes
	docker compose down

ps: ## Show project containers
	docker compose ps

logs: ## Follow project logs
	docker compose logs --tail=100 -f

rebuild: ## Rebuild the images without cache and keep the volumes
	docker compose build --no-cache
	docker compose up --wait

nginx_test: ## Check Nginx configuration
	docker compose exec -T my-01-nginx nginx -t

nginx_reload: nginx_test ## Validate and reload Nginx
	docker compose exec -T my-01-nginx nginx -s reload

check: ## Run the Django deployment and migration checks
	docker compose exec -T my-02-django python manage.py check --deploy
	docker compose exec -T my-02-django python manage.py migrate --check

createsuperuser: ## Create an administrator in the Docker database
	docker compose exec my-02-django python manage.py createsuperuser

exec_backup: ## Save a consistent SQLite snapshot on the host
	@sh scripts/backup.sh
