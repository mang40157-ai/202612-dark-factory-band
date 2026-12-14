# Stage 1 — placeholder until the task specification is published (2026-12-15 02:00 KST).
# Everything here is generic on purpose: no task endpoints, field names or scoring detail.
#
# Build:  docker build -t df-stage-1 .
# Run:    docker run --rm --network=none -p 8080:8080 --env-file .env df-stage-1
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

WORKDIR /app

RUN useradd --create-home --uid 10001 app
COPY --chown=app:app app.py ./

USER app
EXPOSE 8080

CMD ["python", "app.py"]
