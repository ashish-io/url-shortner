# URL Shortener

This FastAPI app creates six-character short links. Anyone can follow a link. Signed-in users can list and delete their own links.

## Start with Docker Compose

From the repository root, set a random, private `SECRET_KEY` in your existing `.env`. For a fresh checkout, this command creates the file only if it does not exist.

```bash
test -e .env || printf 'SECRET_KEY=%s\n' "$(openssl rand -hex 32)" > .env
docker compose up --build -d
docker compose ps
```

Open [registration](http://localhost:8000/registration.html) or [API docs](http://localhost:8000/docs). FastAPI serves the frontend and creates tables on startup. Use `docker compose down` to stop the stack. The `app_data` volume keeps the SQLite database across restarts.

Compose reads `SECRET_KEY` and `BASE_URL` from the environment or `.env`. It defaults to `http://localhost:8000/link` for link generation. It uses a separate database at `sqlite:////data/links.db` and connects to Redis at `redis://redis:6379/0`. Inside the app container, `localhost` points to the app itself.

To override these defaults, export `COMPOSE_DATABASE_URL` or `COMPOSE_REDIS_URL` in your shell before starting Compose. The bundled Redis service still starts. Keep these Compose-specific variables out of the app's `.env` because Settings rejects unknown keys.

## Deploy the Docker image

Build with `docker build -t url-shortener .` or point your host at the Dockerfile. The image runs as UID 10001 and listens on `PORT` (default 8000). Configure these variables on the host. The image excludes the root `.env`.

| Variable | Value |
| --- | --- |
| `DATABASE_URL` | Persistent database URL, e.g. `postgresql+psycopg2://user:password@db.example.com/links` |
| `REDIS_URL` | Provider connection URL, including `rediss://` if TLS is required |
| `SECRET_KEY` | A private random key shared across app instances and retained across deployments |
| `BASE_URL` | Public redirect prefix, e.g. `https://short.example.com/link` without a trailing slash |

## Run locally without Docker

Start Redis on port 6379. Install the dependencies from the repository root.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Set these values in the root `.env` file, replacing the placeholder with the output of `openssl rand -hex 32`.

```dotenv
DATABASE_URL=sqlite:///./links.db
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=replace-with-a-random-key
BASE_URL=http://localhost:8000/link
```

Run `python -m uvicorn app.core.main:app --reload` and open [the frontend](http://localhost:8000).

## API

| Method and path | Purpose | Bearer token |
| --- | --- | --- |
| POST /register | Send username, email and password as JSON | No |
| POST /login | Send username and password as form fields | No |
| POST /link/shortern | Send `{"long_url":"https://example.com"}` to receive a short code | Yes |
| GET /link/{short_code} | Redirect to the original URL with HTTP 302 | No |
| GET /link/my_links | List your links | Yes |
| DELETE /link/{short_code} | Delete your link and remove its cached destination | Yes |

Redis caches destinations for one hour. The redirect route allows 10 requests per IP address per 60 seconds. Further requests within the window return HTTP 429.

## Run the link tests

With the Python environment active, run this from the repository root.

```bash
DATABASE_URL=sqlite:// REDIS_URL=redis://localhost:6379/0 SECRET_KEY=test BASE_URL=http://localhost:8000/link \
  python -m pytest -q app/test/test_link.py
```

Each test uses a fresh in-memory SQLite database and mocked Redis calls. No running API or Redis server is required. The tests cover creation, missing input, authentication, deletion permissions, cache behavior, redirects, missing links and rate limiting.
