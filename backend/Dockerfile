FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY pyproject.toml .
COPY src/ src/
COPY alembic/ alembic/
COPY alembic.ini .

# Install Python dependencies
RUN pip install --no-cache-dir -e .

# Create artifacts directory
RUN mkdir -p artifacts

# Run migrations on startup
CMD alembic upgrade head && uvicorn api.main:app --host 0.0.0.0 --port 8000
