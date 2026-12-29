# Match the local file owner so SQLite can write the database and its journal.
export APP_UID := $(shell id -u)
export APP_GID := $(shell id -g)

.PHONY: bake wipe

bake:
	@sh scripts/init.sh
	docker compose up --build --wait

# Compose validates these variables even when .env is missing during teardown.
wipe:
	@DJANGO_SECRET_KEY=unused DJANGO_ALLOWED_HOSTS=localhost \
		docker compose down --rmi all --volumes --remove-orphans
