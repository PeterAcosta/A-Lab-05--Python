# Django full-stack

Both modes use the same local address. Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
in either mode. Django serves HTTP in development. [Local Docker](#local-docker)
redirects the request to [https://127.0.0.1:8000/](https://127.0.0.1:8000/).

Run one mode at a time. Stop the development server with Ctrl+C before
running `make bake`. Run `make wipe` before switching back to development.


## First-time setup
```bash
cd 01-Django-full-stack
uv sync						# NOTE: Run this only the first time, or whenever dependencies change.
source .venv/bin/activate
cd mysite
python manage.py migrate 	# NOTE: First time, or whenever migrations change
python manage.py runserver
```

## Start the development server
```bash
cd 01-Django-full-stack
source .venv/bin/activate
cd mysite
python manage.py runserver
```


## Migrations
It is essential to create the initial migration for the `users` application **before** applying the initial migrations of any applications that depend on the user model, especially `admin`.


```bash
python manage.py makemigrations users
python manage.py makemigrations   # el resto de tus apps (company, etc.)
python manage.py migrate
```

## Local Docker

Use Docker Engine 25 or later with Compose supporting `start_interval` and `start --wait`,
Make and OpenSSL 3 or later. Run these commands from `01-Django-full-stack/`.

| Command | Action |
| --- | --- |
| `make bake` | Initialize the local environment, build both images, start the containers and wait for them to be healthy |
| `make snap` | Save a snapshot of the shared SQLite database in the local `vol-02-django-snaps/` directory |
| `make wipe` | Remove this project's containers, service images and network, then empty `vol-02-app-staticfiles/` |

`make wipe` keeps `mysite/db.sqlite3`, the source code, `.env`, certificates,
snapshots, base images and the shared Docker build cache.

Nginx binds only to `127.0.0.1:8000`. It redirects plain HTTP to HTTPS
on the same port with a temporary 307 redirect so you can switch back
to HTTP in development. Sign in with
an existing account or run `docker compose exec my-02-django python manage.py createsuperuser`
for a new administrator.

`make bake` runs [scripts/init.sh](scripts/init.sh) to create a private `.env`
from [.env.example](.env.example) and generate the local HTTPS files on first
use. It reuses the files in `docker/resources/01-nginx/include/certs/` on
subsequent runs. Git and Docker builds exclude this directory.

Each `make bake` recreates both containers, copies the certificates and
private key into `01-nginx` at `/etc/nginx/certs/`, then starts the services.
Use `make bake` when creating containers because `docker compose up` alone
skips the copy. A restart of the existing container keeps its copy.

The browser may warn about the local issuer. No system trust settings are
changed. Verify HTTPS for this request using the generated CA certificate.

```bash
curl --cacert docker/resources/01-nginx/include/certs/ca.crt https://127.0.0.1:8000/ -I
```

The certificate covers both `127.0.0.1` and `localhost` and expires after
365 days. For older installations, include `127.0.0.1` in `DJANGO_ALLOWED_HOSTS`
in `.env` and replace certificates issued for `localhost` alone.
For a new set, move the local
`certs/` directory to a private location outside the repository and run
`make bake` again. Never share `.env`, `localhost.key` or an export of the
running Nginx container.

### Services and data

[docker-compose.yaml](docker-compose.yaml) defines a separate project named
`django-crud`. The Dockerfiles and startup scripts live in [docker/](docker/).

| Compose service | Image | Container | Purpose |
| --- | --- | --- | --- |
| `my-01-nginx` | `01-image-nginx` | `01-nginx` | HTTPS, static files and reverse proxy |
| `my-02-django` | `02-image-django` | `02-django` | Gunicorn with one worker running `config.settings.prod` |

Use the service names with `docker compose exec`. Run `make wipe` before
switching to another project that reuses these container and image names.

Run [`./go-container.sh`](go-container.sh) to list all running Docker
containers. Enter the number shown next to `01-nginx` or `02-django`.
Both containers open Bash. The prompt shows the service number and base
image in yellow, the user and hostname in red, and the current directory
in blue. Fixed hostnames keep `root@01-nginx` and `django@02-django`
in the prompts across container recreations. Type `exit` to return to the menu.

In either container, run `mc` to open Midnight Commander and press F10 to
quit. Bash uses `ls --color=auto` and provides the shortcuts `ll` for
`ls -alF` and `lk` for `ls -l`.

`make bake` creates `vol-02-app-staticfiles/` on the host. Django mounts
it at `/app/staticfiles` and runs `collectstatic` on startup. Nginx mounts
the same directory read-only at `/var/www/01--crud/static` and serves it
under `/static/`. It also mounts the [site configuration](vol-01-nginx-conf.d/)
read-only. Edit the original files in `mysite/static/` or each app's
`static/` directory. The shared directory contains only generated copies.

**Development and Docker share `mysite/db.sqlite3`.** Changes to users,
passwords and permissions in either environment affect the same file.
On startup Django applies migrations to that file. It mounts `./mysite`
at `/app/mysite` so SQLite can create its journal beside the database.
The application, configuration, templates, static sources and
`manage.py` are mounted read-only inside it. Nginx has no access to this directory.

Run `make bake` as the owner of the checkout. The image runs Django with
that user's numeric UID and GID so it can write to the mounted directory.
Development and Docker use separate session and CSRF cookies. Sign in
separately in each mode.

To check the running deployment, run
`docker compose exec my-02-django python manage.py check --deploy`.
The local Docker configuration disables HSTS so that HTTP remains available
when switching back to development. Django may report `security.W004`.
HTTPS redirects and secure cookies remain enabled in Docker.

Run `make snap` while `02-django` is running. The container takes a snapshot
of `/app/mysite/db.sqlite3` and checks its integrity before saving it to the
host. If the container is stopped, the command exits without creating a
file. Snapshots use the host's local date and time in the format
`YYYY-MM-DD--HH:MM:SS--django-crud.sqlite3`. If a file already exists for
that second, the command exits without overwriting it.

Keep a private copy of snapshots off the host. The database
is excluded from the Docker image but tracked by Git. Use only test data
and review database changes before committing or pulling.

### Using a shared Nginx on another host

1. Create a separate private `.env` using a new random `DJANGO_SECRET_KEY`
   (for example, generate one with `openssl rand -hex 48`). Set
   `DJANGO_ALLOWED_HOSTS` to the actual hostnames, separated by commas.
   Leave out the local `DJANGO_HSTS_SECONDS=0` override once HTTPS is permanent.
2. Run `install -d -m 0755 ./vol-02-app-staticfiles` as the checkout owner.
   Start Django alone with `docker compose up --build --wait my-02-django`.
   It publishes no host port.
3. Attach the shared proxy to `01-net-django` as an external Docker
   network. Bind-mount the absolute path to this project's
   `vol-02-app-staticfiles/` directory read-only at
   `/var/www/01--crud/static`. Keep `mysite/` private.
4. Use [01--crud.conf](vol-01-nginx-conf.d/01--crud.conf) as a reference
   for the upstream `crud-django:8000` and `/static/`. Use the public domain,
   HTTPS port and real certificate on that proxy. Include the
   [proxy headers](docker/resources/01-nginx/include/proxy-django.conf)
   so the proxy sets the original host and scheme for Django.

This bind mount lets Django write to the source directory. Before a public
deployment, isolate the writable data from the code, use a separate database
with private credentials and review registration and directory visibility.

## User directory

The public home page at `/` shows role counts. Public registration is
enabled by default in development and disabled by default in Docker.
When enabled, **Create account** registers an active Member and signs
them in. Anyone who registers can view the directory, including email
addresses. When disabled, the links disappear and `/accounts/signup/`
returns 404. Authorized users can still create accounts in the directory.

- For Docker, set `DJANGO_ALLOW_REGISTRATION=True` or `False` in `.env`
  and run `make bake` to apply the change.
- The development server reads the shell environment. To disable signup,
  run `DJANGO_ALLOW_REGISTRATION=False uv run python mysite/manage.py runserver`
  from the project root.

Existing users can choose **Sign in** or open `/accounts/login/`.
After registration or sign-in, Django opens the requested page or defaults to `/users/`.
**Sign out** posts to `/accounts/logout/` and returns to the home page.

### Sign-in limits

The directory and Django admin share a counter per username. Five failed
sign-ins within 15 minutes pause sign-in for 15 minutes from the fifth
failure. Blocked requests do not extend the pause. A successful sign-in
clears previous failures. Django logs failures with a pseudonymous identifier
and keeps the account active.

The counter uses Django's local memory cache with one Gunicorn worker.
Restarting the worker clears counters. Use a shared cache before running
multiple workers or replicas. Nginx also limits POSTs to both login forms
to an average of 10 per minute per client IP, allowing 10 in a burst.
Excess requests receive HTTP 429. Use the same limit on any shared proxy.

### Account management

For a new development database, create the first administrator from
`01-Django-full-stack/` with `uv run python mysite/manage.py createsuperuser`.

Signed-in users can browse the directory and view profiles. Creating an
account for someone else requires `users.add_user`. All signed-in users
can edit their own username, email, first name and last name without
special permissions. Select your name in the top bar, then
**Edit user**. Your role is read-only.

Members can edit and delete only their own account, even if granted
`users.change_user` or `users.delete_user`. To delete your account as a
member, open your profile, select **Delete**, then **Delete my account**.
This permanently deletes the account, signs you out and returns you to the home page.

Staff can edit member profiles with `users.change_user` and delete member
accounts with `users.delete_user`. Administrators can edit any profile.
Staff and administrators cannot delete themselves in the directory or
Django admin. Both protect the last active administrator with panel access.
Django admin checks each selected account and rejects the entire bulk
deletion if any account is protected.

To change your password, use the **Change password** section at the bottom
of **Edit user**. Enter your current password, then enter and confirm the new password.
Changing your password keeps this session signed in and saves no other
profile changes.

The directory and profile show read-only status labels. To activate or
deactivate an account, open **Edit user**, choose **Active** or **Inactive**
under **Account access**, and select **Save changes**.

Administrators can change account status, including their own. Before
deactivating or demoting the last active administrator with access to
Django admin, activate another superuser with staff access.
Staff can change the status of members only. When editing a member, staff
without `users.change_user` see a status-only form.
Members can see statuses but cannot change them.

Under **Edit user → Account access**, administrators can assign another
account the Member, Staff or Administrator role. Administrator grants full
Django superuser access. Changing a role preserves group memberships and
individually assigned permissions.

### Template structure

- `mysite/templates/layout.html` shares the document and theme across the
  home page, sign-in page and workspace.
- `mysite/templates/base.html` defines the workspace shell and navigation.
- `mysite/apps/accounts/templates/accounts/` contains the sign-in and registration
  forms and their shared layout. The app uses the existing `users.User` model.
- `mysite/templates/components/` contains shared field, message, icon and
  pagination templates.
- `mysite/apps/users/templates/users/base.html` extends the shell with the
  user navigation and help dialog. Each user page extends this layout.
- `mysite/apps/users/templates/users/includes/` contains the directory
  toolbar, metrics, rows and profile fragments.
- `mysite/static/` contains the shared styles, scripts and SVGs. The icon
  sprite uses Lucide icons under the bundled license in `static/images/`.
- `mysite/apps/users/static/users/` contains directory styles, illustrations
  and progressive enhancements. No frontend build or CDN is required.

Search, filters, ordering and pagination use GET parameters. The displayed
roles reflect Django's existing superuser and staff flags. Profile fields
are limited to username, email, first name and last name.

### Local checks

Run from `01-Django-full-stack/` after syncing with uv.

```bash
uv run python mysite/manage.py test apps.accounts apps.users apps.faker
uv run python mysite/manage.py makemigrations --check --dry-run
uv run python mysite/manage.py migrate --check
uv run djlint mysite/templates mysite/apps/users/templates mysite/apps/accounts/templates --lint
```

## Test user generator

Sign in to open the development-only [Faker app](mysite/apps/faker/README.md)
at `/faker/`. Select a locale and 1–10 accounts per batch. Previewing the
examples does not save anything. Generating accounts requires permission
to add users. Generated accounts are also visible in local Docker.

```bash
uv run python mysite/manage.py test apps.faker
```
