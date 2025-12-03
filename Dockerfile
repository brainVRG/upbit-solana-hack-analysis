# 1. Base Image: Use Python 3.10 (slim version) as the foundation.
FROM python:3.10-slim

# 2. Working Directory: Set /app as the working directory inside the container.
WORKDIR /app

# 3. System Dependencies: Install essential system packages (e.g., git, build-essential) required for library compilation.
RUN apt-get update && apt-get install -y \
    build-essential \
    git \
    && rm -rf /var/lib/apt/lists/*

# 4. Preparation: Copy the requirements.txt file to the container.
COPY requirements.txt .

# 5. Install Dependencies: Install Python libraries (disable cache for a lighter image).
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copy Source: Copy all files from the host machine to the container's /app directory.
COPY . .

# 7. Default Command: Keep the container running in an idle state (prevents immediate exit).
CMD ["tail", "-f", "/dev/null"]