FROM python:3.11-slim

WORKDIR /app

# Install backend dependencies (worker needs same env as backend)
COPY backend/requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install rq

# Copy backend code so imports work (e.g. app.db.base)
COPY backend/app /app/app

# Copy worker specific code
COPY worker/app /app/worker/app

# Set python path to include /app so "app.x" imports work
ENV PYTHONPATH=/app

# Run RQ worker
CMD ["python", "/app/worker/app/main.py"]
