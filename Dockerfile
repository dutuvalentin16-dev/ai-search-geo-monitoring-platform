FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home appuser
COPY geo ./geo
USER appuser
EXPOSE 8000
CMD ["uvicorn", "geo.api:app", "--host", "0.0.0.0", "--port", "8000"]
