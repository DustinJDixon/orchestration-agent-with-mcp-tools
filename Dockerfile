FROM public.ecr.aws/docker/library/python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY pyproject.toml ./
COPY uv.lock ./

# Copy application code
COPY agents/ ./agents/
COPY tools/ ./tools/
COPY config/ ./config/
COPY repossession_agent_handler.py ./

# Install uv for faster dependency management
RUN pip install --no-cache-dir uv

# Install dependencies using uv
RUN uv pip install --system -e .

# Expose port for the agent
EXPOSE 8080

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Run the agent handler
CMD ["python", "repossession_agent_handler.py"]
