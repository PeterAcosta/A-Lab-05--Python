#!/bin/sh
set -eu
umask 077

container=$(docker compose ps -q --status running my-02-django)
if [ -z "$container" ]; then
    echo "Snapshot skipped: 02-django is not running. Start it with make bake." >&2
    exit 1
fi

directory=vol-x-02-django-snaps
snapshot="$directory/$(date +%Y-%m-%d--%H:%M:%S)--django-crud.sqlite3"
mkdir -p "$directory"
temp=$(mktemp "$directory/.snap-XXXXXX.part")
trap 'rm -f "$temp"' EXIT
docker compose exec -T my-02-django python - > "$temp" <<'PY'
import sqlite3
import sys

source = sqlite3.connect("file:/app/mysite/db.sqlite3?mode=ro", uri=True)
snapshot = sqlite3.connect(":memory:")
source.backup(snapshot)
if snapshot.execute("PRAGMA quick_check").fetchone() != ("ok",):
    sys.exit("SQLite snapshot failed its integrity check.")
sys.stdout.buffer.write(snapshot.serialize())
PY

# Never overwrite a snapshot created in the same second.
ln "$temp" "$snapshot"
printf 'Saved %s\n' "$snapshot"
