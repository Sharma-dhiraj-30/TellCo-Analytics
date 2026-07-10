# TellCo Telecom Analytics - Dockerfile
# Builds an image that serves the Streamlit dashboard.
# Build:  docker build -t tellco-analytics .
# Run:    docker run -p 8501:8501 tellco-analytics

FROM python:3.11-slim

WORKDIR /app

# System deps for pandas/sklearn wheels
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY setup.py .
COPY tellco_analytics/ tellco_analytics/
RUN pip install --no-cache-dir -e .

COPY dashboard/ dashboard/
COPY reports/ reports/

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

ENTRYPOINT ["streamlit", "run", "dashboard/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
