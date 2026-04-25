FROM python:3.11-slim

WORKDIR /app

# Install system dependencies that might be needed by FAISS or ML libraries
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy all project files into the container
COPY . .

# The CMD will be overridden by docker-compose for each specific service
CMD ["python"]
