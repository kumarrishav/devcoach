FROM python:3.12-slim

WORKDIR /srv

# Node is needed for the Zero.xyz sidecar (scripts/zero_sidecar) — the real
# @zeroxyz/sdk is TS-only, called from Python via subprocess.
RUN apt-get update && apt-get install -y --no-install-recommends curl gnupg \
    && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY scripts/zero_sidecar ./scripts/zero_sidecar
RUN cd scripts/zero_sidecar && npm install --omit=dev

COPY app ./app
COPY alembic.ini .
COPY app/db/migrations ./app/db/migrations

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
