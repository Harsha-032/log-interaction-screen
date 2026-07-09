FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Render exposes a dynamic PORT environment variable. We default to 8000 for local testing.
ENV PORT=8000
EXPOSE $PORT

# Start Uvicorn bound to 0.0.0.0 and the configured PORT
CMD uvicorn main:app --host 0.0.0.0 --port $PORT
