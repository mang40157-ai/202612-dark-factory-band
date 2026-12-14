# Stage 1 — build, run, and what passing looks like

Placeholder skeleton. The stage definition is fixed after the task specification is published at the
2026-12-15 02:00 KST kick-off; this folder only has to prove the container plumbing works.

## Build

```sh
docker build -t df-stage-1 .
```

## Run, with no outbound network

```sh
cp .env.example .env        # then fill in your own values; .env is git-ignored
docker run --rm --network=none -p 8080:8080 --env-file .env df-stage-1
```

## Configuration

- `PORT` — listening port, default `8080`, read from the environment.
- No secret is baked into the image or this folder. Secrets reach the process only through
  `--env-file .env`, and `.env` never leaves the machine that runs it.
- `.env.example` lists variable names with empty or placeholder values and nothing else.

## What a passing run looks like

1. `docker build` exits 0 with no network fetches of credentials.
2. `docker run --network=none` keeps the container up, and the log shows the service listening on the port.
3. `curl -fsS localhost:8080/health` answers 200 with a JSON body.
4. The process runs as a non-root user (uid 10001).

## Self-check

```sh
docker build -t df-stage-1 . \
  && docker run --rm -d --name df-1 --network=none -p 8080:8080 --env-file .env df-stage-1 \
  && sleep 2 && curl -fsS localhost:8080/health && docker rm -f df-1
```

## Layout

| File | Purpose |
|---|---|
| `Dockerfile` | python:3.12-slim, non-root user 10001, `CMD python app.py` |
| `app.py` | standard-library HTTP service; `/health` returns `{"status": "ok"}` |
| `RUN.md` | this file — commands and the pass condition |
| `.env.example` | variable names only; real values live in an untracked `.env` |
