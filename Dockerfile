# Container for the PM assessment app (deployed to Google Cloud Run)
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first so Docker can cache this layer
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# App code only (see .dockerignore for what is left out)
COPY app.py config.py questions.py database.py project_service.py submission_service.py email_service.py ./

# Cloud Run sends traffic to the port in $PORT (8080 by default)
ENV PORT=8080
EXPOSE 8080

CMD streamlit run app.py \
    --server.port=${PORT} \
    --server.address=0.0.0.0 \
    --server.headless=true
