# Stage 1 — build, run, and what passing looks like

Placeholder skeleton. The stage definition is fixed after the task specification is published at the
2026-12-15 02:00 KST kick-off; this folder only has to prove the container plumbing works.

## Build

```sh
docker build -t df-stage-1 .
```

## Clean-start check — no outbound network

A container started with no network stack cannot publish a port to the host, so the check runs inside
the container rather than through `localhost` on the host.

```sh
docker run --rm -d --name df-1 --network=none df-stage-1
docker exec df-1 python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=5).read().decode())"
docker rm -f df-1
```

Expected output: `{"status": "ok", "stage": 1}` and exit code 0.

## Run the way a reviewer would

With a normal network and a published port:

```sh
docker run --rm -p 8080:8080 df-stage-1
curl -fsS localhost:8080/health
```

## Configuration

- `PORT` — listening port, default `8080`, read from the environment. Set it with `-e PORT=…`.
- Secrets, if this stage ever needs one, reach the process only through an environment file:
  `docker run --env-file .env …`. That file stays on the machine that runs it and is never committed;
  `.env.example` carries the variable names with empty values, nothing else.
- No credential is baked into the image or written anywhere in this folder.

## What a passing run looks like

1. `docker build` exits 0.
2. `docker run --network=none` keeps the container up, and `docker logs` shows the service listening.
3. The health request answered from inside the container returns 200 with `{"status": "ok", "stage": 1}`.
4. The process runs as a non-root user (uid 10001).

## Layout

| File | Purpose |
|---|---|
| `Dockerfile` | python:3.12-slim, non-root user 10001, `CMD python app.py` |
| `app.py` | standard-library HTTP service; `/health` returns `{"status": "ok", "stage": 1}` |
| `RUN.md` | this file — commands and the pass condition |
| `.env.example` | variable names only; real values live in an untracked `.env` |
