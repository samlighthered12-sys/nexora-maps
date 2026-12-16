# Nexora Maps

Proyecto académico y demostrativo de alcance amplio. Incluye Mesa Libre como aplicación de restaurantes y Nexora Maps como plataforma geográfica.

## Regla principal
Python es el centro de la lógica del backend. La interfaz usa React + TypeScript para navegador, mapas y cámara.

## Estado actual
- Etapa 0: estructura raíz y configuración base.
- Núcleo del backend Python con FastAPI.

## Cómo ejecutar el backend en local
1. Entrar a `aplicaciones/api`.
2. Crear y activar entorno virtual con Python 3.12.
3. Instalar dependencias: `pip install -e ".[dev]"`.
4. Copiar `.env.example` a `.env`.
5. Ejecutar: `uvicorn aplicacion.principal:app --reload --port 8000`.
6. Abrir `http://localhost:8000/salud` y `http://localhost:8000/docs`.

## Pruebas
Desde `aplicaciones/api` con el entorno activo:
`pytest`