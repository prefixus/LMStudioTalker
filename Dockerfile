# Base image
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install system dependencies
# portaudio19-dev is needed for sounddevice, espeak for pyttsx3 (on linux)
# git is often useful.
RUN apt-get update && apt-get install -y \
    portaudio19-dev \
    libasound2-dev \
    espeak \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Default command
CMD ["python", "src/main.py"]
