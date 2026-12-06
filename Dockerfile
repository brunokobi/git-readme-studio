# One image: builds the studio (React) and serves it together with the API.

FROM node:20-alpine AS studio
WORKDIR /web
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 FRONTEND_DIST=/srv/static
WORKDIR /srv

COPY backend/requirements.txt .
RUN pip install -r requirements.txt

COPY backend/app ./app
COPY --from=studio /web/dist ./static
RUN useradd --create-home --uid 10001 studio
USER studio

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --retries=3 --start-period=30s --start-interval=2s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=3)"

# One worker keeps the in-memory cache and limiter shared.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
