FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/src
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src ./src
COPY config ./config
COPY data ./data
RUN useradd --uid 10001 --no-create-home app && mkdir -p /app/out && chown app /app/out
USER app
EXPOSE 8000
CMD ["uvicorn", "claimpilot.api:app", "--host", "0.0.0.0", "--port", "8000"]
