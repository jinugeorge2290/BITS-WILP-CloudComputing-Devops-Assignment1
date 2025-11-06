# Use Python 3.11 slim base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy dependencies and install
COPY dependencies.txt .
RUN pip install --no-cache-dir -r dependencies.txt

# Copy application code
COPY main.py .

# Expose the app port
EXPOSE 8000

# Default command to start the ASGI app using Uvicorn
CMD ["uvicorn", "main:asgi_app", "--host", "0.0.0.0", "--port", "8000"]

