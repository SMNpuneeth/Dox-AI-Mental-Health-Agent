FROM python:3.11-slim

WORKDIR /app

# System deps (none required for this project, keep image small)

# Copy only dependency manifest first for better layer caching
COPY requirements.txt ./

RUN pip install --no-cache-dir -r requirements.txt

# Copy the application
COPY . .

EXPOSE 8000

# Run FastAPI web server
# web/server.py uses uvicorn to expose app_ on 127.0.0.1:8000.
CMD ["python", "web/server.py"]

