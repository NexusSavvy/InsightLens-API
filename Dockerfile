# Dockerfile

# Step 1: Use an official, lightweight Python image as the base.
# python:3.9-slim is a good choice for production as it's smaller than the full version.
FROM python:3.9-slim

# Step 2: Set the working directory inside the container.
# This is where our application code will live.
WORKDIR /app

# Step 3: Copy the requirements file into the container first.
# This is a Docker optimization. If requirements.txt doesn't change,
# Docker can use a cached layer for the installation, speeding up future builds.
COPY requirements.txt .

# Step 4: Install the Python dependencies.
# --no-cache-dir ensures that pip doesn't store the download cache, keeping the image size smaller.
RUN pip install --no-cache-dir -r requirements.txt

# Step 5: Copy the rest of your application's code into the container.
# This includes main.py and the entire 'services' directory.
COPY . .

# Step 6: Define the command to run when the container starts.
# - We use uvicorn to run the FastAPI application.
# - --host 0.0.0.0 is crucial for exposing the application outside the container.
# - --port 10000 is the port the app will listen on *inside* the container.
#   Render will automatically map its external port 80/443 to this internal port.
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "10000"]
