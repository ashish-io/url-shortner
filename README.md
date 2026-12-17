# URL Shortener

This FastAPI app creates six-character short links. Anyone can follow a link. Signed-in users can list and delete their own links.

## Run locally

From the repository root, create a Python environment and install the dependencies. The app also imports PyJWT and uses python-multipart for login. Both are missing from the current requirements file.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt PyJWT python-multipart
```

Start Redis on `localhost:6379`. Set the following environment variables in the API terminal, or put equivalent values in a root `.env` file. Keep the secret key private.

```bash
export DATABASE_URL=sqlite:///./links.db
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export BASE_URL=http://localhost:8000/link
python -m uvicorn app.core.main:app --reload
```

The app creates database tables on startup. Include `/link` in `BASE_URL` so the URLs returned by the link list point to the redirect route.

Open [API docs](http://localhost:8000/docs) or serve the frontend from a second terminal with `python3 -m http.server 8080 --directory frontend`. Start at [registration](http://localhost:8080/registration.html).

## API

| Method and path | Purpose | Bearer token |
| --- | --- | --- |
| POST /register | Send username, email and password as JSON | No |
| POST /login | Send username and password as form fields | No |
| POST /link/shortern | Send `{"long_url":"https://example.com"}` to receive a short code | Yes |
| GET /link/{short_code} | Redirect to the original URL with HTTP 302 | No |
| GET /user/mylinks | List your links | Yes |
| DELETE /link/{short_code} | Delete your link and remove its cached destination | Yes |

Redis caches destinations for one hour. The redirect route allows 10 requests per IP address per 60 seconds. Further requests within the window return HTTP 429.

## Run the link tests

With the Python environment active, run this from the repository root.

```bash
DATABASE_URL=sqlite:// SECRET_KEY=test BASE_URL=http://localhost:8000/link \
  python -m pytest -q app/test/test_link.py
```

Each test uses a fresh in-memory SQLite database and mocked Redis calls. No running API or Redis server is required. The tests cover creation, missing input, authentication, deletion permissions, cache behavior, redirects, missing links and rate limiting.
