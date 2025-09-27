# Dockerfile for Automation System with Dynamic Queries
# ===================================================
# Optimized for Azure deployment with SQL Server connectivity

FROM python:3.11-slim

# Set metadata
LABEL maintainer="Automation Team"
LABEL description="TMS-OTM Automation System with Dynamic SQL Queries"
LABEL version="1.0"

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    # Essential tools
    curl \
    wget \
    gnupg2 \
    # ODBC dependencies
    unixodbc \
    unixodbc-dev \
    # Build tools (needed for some Python packages)
    gcc \
    g++ \
    # Cleanup
    && rm -rf /var/lib/apt/lists/*

# Install Microsoft ODBC Driver 18 for SQL Server
RUN curl https://packages.microsoft.com/keys/microsoft.asc | apt-key add - \
    && curl https://packages.microsoft.com/config/debian/11/prod.list > /etc/apt/sources.list.d/mssql-release.list \
    && apt-get update \
    && ACCEPT_EULA=Y apt-get install -y msodbcsql18 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better Docker layer caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src/ ./src/
COPY .env.template .env

# Create logs directory
RUN mkdir -p logs

# Create non-root user for security
RUN groupadd -r automation && useradd -r -g automation automation
RUN chown -R automation:automation /app
USER automation

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD python -c "import sys; sys.path.append('src'); from core.config import load_config; load_config()" || exit 1

# Default command - run scheduler
CMD ["python", "src/main.py", "scheduler"]

# Alternative commands for specific tasks:
# docker run ... python src/main.py task1
# docker run ... python src/main.py task2  
# docker run ... python src/main.py task3