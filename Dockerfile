FROM node:20-alpine AS web
WORKDIR /web
COPY aplicaciones/interfaz_web/package.json ./
RUN npm install
COPY aplicaciones/interfaz_web/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
COPY aplicaciones/api/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY aplicaciones/api/aplicacion ./aplicacion
COPY --from=web /web/dist ./estaticos
ENV ENTORNO=produccion
EXPOSE 8000
CMD ["sh", "-c", "uvicorn aplicacion.principal:app --host 0.0.0.0 --port ${PORT:-8000}"]