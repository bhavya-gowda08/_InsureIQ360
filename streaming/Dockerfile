FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY backend ./backend
COPY streaming ./streaming

CMD ["python", "-m", "streaming.databricks_writer"]
