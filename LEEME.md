# Nexora Maps y Mesa Libre

Proyecto academico demostrativo. Backend en Python (FastAPI + SQLAlchemy) y frontend React + TypeScript con mapas Leaflet (modo ligero) y MapLibre GL JS (modo avanzado).

## Regla principal
Python concentra la logica de negocio, simulacion, datos y API. La interfaz usa tecnologias web por capacidad del navegador.

## Estructura
- `aplicaciones/api`: backend FastAPI modular.
- `aplicaciones/interfaz_web`: interfaz React + TypeScript.
- `base_datos`: migraciones SQL, politicas RLS y semillas para Supabase/PostgreSQL.
- `guiones`: utilidades de mantenimiento y semillas.
- `documentacion`: arquitectura, limites, seguridad y guia.
- `infraestructura`: configuracion de Railway y Supabase.

## Ejecutar en local
Backend:
```powershell
cd aplicaciones\api
.\.venv\Scripts\Activate.ps1
uvicorn aplicacion.principal:app --reload --port 8000

$ErrorActionPreference = "Continue"
$raiz = "C:\Users\elver\Downloads\Nexora Maps"
$utf8 = New-Object System.Text.UTF8Encoding($false)
Set-Location $raiz

Write-Host "=== 1. Limpieza de restos y venv raiz ===" -ForegroundColor Cyan
@(
  "render.yaml",
  "aplicaciones\api\vercel.json",
  "aplicaciones\api\index.py",
  "aplicaciones\api\runtime.txt",
  "aplicaciones\api\railway.toml"
) | ForEach-Object {
  $p = Join-Path $raiz $_
  if (Test-Path $p) { Remove-Item $p -Force }
}
if (Test-Path (Join-Path $raiz ".venv")) {
  Remove-Item (Join-Path $raiz ".venv") -Recurse -Force -ErrorAction SilentlyContinue
}

function Escribir($rel, $txt) {
  $full = Join-Path $raiz $rel
  $dir = Split-Path $full -Parent
  if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
  [System.IO.File]::WriteAllText($full, $txt, $utf8)
}

function Carpeta($rel) {
  $full = Join-Path $raiz $rel
  if (-not (Test-Path $full)) { New-Item -ItemType Directory -Path $full -Force | Out-Null }
  $gk = Join-Path $full ".gitkeep"
  if (-not (Test-Path $gk)) { [System.IO.File]::WriteAllText($gk, "", $utf8) }
}

Write-Host "=== 2. Estructura del reporte ===" -ForegroundColor Cyan
@(
  "aplicaciones/interfaz_web/fuente/aplicacion",
  "aplicaciones/interfaz_web/fuente/compartido/servicios",
  "aplicaciones/interfaz_web/fuente/mesa_libre/restaurantes",
  "aplicaciones/interfaz_web/fuente/mesa_libre/menus",
  "aplicaciones/interfaz_web/fuente/mesa_libre/resenas",
  "aplicaciones/interfaz_web/fuente/mesa_libre/reservaciones",
  "aplicaciones/interfaz_web/fuente/nexora_maps/mapa",
  "aplicaciones/interfaz_web/fuente/nexora_maps/lugares",
  "aplicaciones/interfaz_web/fuente/nexora_maps/actividad",
  "aplicaciones/interfaz_web/fuente/nexora_maps/rutas",
  "aplicaciones/interfaz_web/fuente/nexora_maps/social",
  "aplicaciones/interfaz_web/fuente/nexora_maps/estudio",
  "aplicaciones/interfaz_web/fuente/nexora_maps/control",
  "aplicaciones/interfaz_web/fuente/nexora_maps/boletin",
  "aplicaciones/interfaz_web/fuente/nexora_maps/configuracion",
  "aplicaciones/interfaz_web/fuente/internacionalizacion/es",
  "aplicaciones/interfaz_web/fuente/internacionalizacion/en",
  "aplicaciones/interfaz_web/fuente/estilos/temas",
  "aplicaciones/interfaz_web/publico/iconos",
  "aplicaciones/api/aplicacion/nucleo",
  "aplicaciones/api/aplicacion/api/v1",
  "aplicaciones/api/aplicacion/compartido",
  "aplicaciones/api/aplicacion/mesa_libre/restaurantes",
  "aplicaciones/api/aplicacion/mesa_libre/menus",
  "aplicaciones/api/aplicacion/mesa_libre/resenas",
  "aplicaciones/api/aplicacion/mesa_libre/reservaciones",
  "aplicaciones/api/aplicacion/nexora_maps/lugares",
  "aplicaciones/api/aplicacion/nexora_maps/geografia",
  "aplicaciones/api/aplicacion/nexora_maps/actividad",
  "aplicaciones/api/aplicacion/nexora_maps/social",
  "aplicaciones/api/aplicacion/nexora_maps/estudio",
  "aplicaciones/api/aplicacion/nexora_maps/moderacion",
  "aplicaciones/api/aplicacion/nexora_maps/control",
  "aplicaciones/api/aplicacion/nexora_maps/boletin",
  "aplicaciones/api/pruebas",
  "base_datos/migraciones",
  "base_datos/semillas",
  "base_datos/politicas",
  "base_datos/funciones",
  "base_datos/pruebas",
  "guiones/importar_datos",
  "guiones/comprimir_medios",
  "guiones/semillas_demo",
  "guiones/mantenimiento",
  "documentacion/arquitectura/decisiones",
  "documentacion/arquitectura/diagramas",
  "documentacion/arquitectura/limites",
  "documentacion/base_datos",
  "documentacion/seguridad",
  "documentacion/guia_usuario",
  "infraestructura/railway",
  "infraestructura/supabase"
) | ForEach-Object { Carpeta $_ }

Write-Host "=== 3. Raiz: Docker, Railway, Docs, SQL ===" -ForegroundColor Cyan

Escribir ".gitignore" @'
.venv/
venv/
__pycache__/
*.py[cod]
*.egg-info/
.pytest_cache/
.ruff_cache/
node_modules/
dist/
estaticos/
.vite/
.env
.env.*
!.env.example
.vscode/
.idea/
.DS_Store
Thumbs.db
*.log
*.db
*.sqlite3