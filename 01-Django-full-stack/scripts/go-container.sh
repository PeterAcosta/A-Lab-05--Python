#!/bin/sh
set -eu

case "${1:-}" in
    01|nginx)  service=my-01-nginx ;;
    02|django) service=my-02-django ;;
    *) echo "Usage: $0 {01|nginx|02|django}" >&2; exit 1 ;;
esac
exec docker compose exec "$service" bash
