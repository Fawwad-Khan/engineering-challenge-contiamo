FROM python:3.13-slim AS backend-build

# Install required system dependencies
RUN apt-get update \
    && apt-get install -y \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app

COPY ./pyproject.toml ./uv.lock ./
RUN uv sync --no-config --no-dev --frozen --no-install-project

COPY ./src /app/src
RUN uv sync --no-dev --frozen

FROM python:3.13-slim AS app

# This "enables" the virtualenv that we installed in the build stage
ENV PATH="/app/.venv/bin:$PATH"

# Copy Python dependencies and source
COPY --from=backend-build /app/.venv /app/.venv
COPY --from=backend-build /app/src /app/src

# Security: create non-root user
RUN mkdir /nonexistent # the default home dir for nobody
RUN chown -R nobody:nogroup /app && chown -R nobody:nogroup /nonexistent
USER nobody
WORKDIR /app

# Environment variables
ENV UVICORN_HOST="0.0.0.0"
ENV UVICORN_PORT="8080"
EXPOSE 8080


HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD python /app/src/whats_for_dinner/cmds/healthcheck.py

CMD ["uvicorn", "whats_for_dinner.app:create_app", "--factory"]
