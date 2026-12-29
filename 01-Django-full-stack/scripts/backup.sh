#!/bin/sh
set -eu
umask 077

mkdir -p vol-02-var-backups
temp=$(mktemp "vol-02-var-backups/crud-$(date -u +%Y%m%d-%H%M%S)-XXXXXX.part")
trap 'rm -f "$temp"' EXIT
docker compose exec -T my-02-django python -c '
import sqlite3
import sys

source = sqlite3.connect("file:/app/mysite/db.sqlite3?mode=ro", uri=True)
snapshot = sqlite3.connect(":memory:")
source.backup(snapshot)
sys.stdout.buffer.write(snapshot.serialize())
' > "$temp"
backup="${temp%.part}.sqlite3"
mv "$temp" "$backup"
trap - EXIT
printf 'Saved %s\n' "$backup"
