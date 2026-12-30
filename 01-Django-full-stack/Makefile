# Match the local file owner so SQLite can write the database and its journal.
export APP_UID := $(shell id -u)
export APP_GID := $(shell id -g)
NGINX_CERTS := docker/resources/01-nginx/include/certs

.PHONY: bake snap wipe

bake:
	@sh scripts/init.sh "$(NGINX_CERTS)"
	@test ! -L ./vol-x-02-app-staticfiles
	install -d -m 0755 ./vol-x-02-app-staticfiles
	docker compose create --build --force-recreate
	docker compose cp "$(NGINX_CERTS)" my-01-nginx:/etc/nginx/
	docker compose start --wait

snap:
	@sh scripts/snap.sh

# Compose validates these variables even when .env is missing during teardown.
wipe:
	@DJANGO_SECRET_KEY=unused DJANGO_ALLOWED_HOSTS=localhost \
		docker compose down --rmi all --remove-orphans
	@if [ -d ./vol-x-02-app-staticfiles ]; then \
		find ./vol-x-02-app-staticfiles -xdev -mindepth 1 -delete; \
	fi
