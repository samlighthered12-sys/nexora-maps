FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY aplicaciones/api/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

COPY aplicaciones/api/aplicacion ./aplicacion

EXPOSE 8000

CMD ["sh", "-c", "uvicorn aplicacion.principal:app --host 0.0.0.0 --port ${PORT:-8000}"]
