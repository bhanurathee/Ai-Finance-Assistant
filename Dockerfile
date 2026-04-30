FROM python:3.10-slim

# Install system dependencies including Tesseract for OCR
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    libgl1 \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirement files first to leverage Docker cache
COPY backend/requirements.txt ./

# Install python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY backend/ ./backend/
COPY frontend/ ./frontend/

# Set the working directory to backend so gunicorn finds app.py easily
WORKDIR /app/backend

# Use PORT environment variable, defaulting to 5000
ENV PORT=5000

# Expose the port
EXPOSE $PORT

# Command to run the application using gunicorn
CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:$PORT --workers 2 --timeout 120 app:app"]
