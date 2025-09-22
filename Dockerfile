# Use Python slim image
FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY locust_scripts/ ./locust_scripts/
COPY flows/ ./flows/
COPY lib/ ./lib/
COPY generated/ ./generated/

# Create results directory
RUN mkdir -p /app/results

# Default entrypoint is locust, so we can pass args at runtime
ENTRYPOINT ["locust"]
