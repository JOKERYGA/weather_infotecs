# pull official base image
FROM python:3.12-slim

# Non-root user
RUN addgroup --system app && adduser --system --group app

WORKDIR /usr/src/app

# Environment
ENV POETRY_VERSION=1.8.3 \
    PYTHONPATH=/usr/src/app/src \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install poetry
RUN apt-get update && \
    apt-get install -y --no-install-recommends curl && \
    curl -sSL https://install.python-poetry.org | python3 - && \
    pip install "poetry==$POETRY_VERSION" && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# Install deps (without dev)
COPY poetry.lock pyproject.toml ./
RUN poetry config virtualenvs.create false && \
    poetry install --no-interaction --no-ansi --without dev

# Copy source
COPY ./src /usr/src/app/src

# Switch user
USER app

EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]