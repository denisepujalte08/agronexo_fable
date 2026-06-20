# AgroNexo

Sistema de análisis geoespacial para agricultura de precisión. Procesa ortomosaicos multiespectrales (GeoTIFF), calcula índices de vegetación, detecta zonas anómalas y genera diagnósticos con prescripciones de aplicación variable.

## Arquitectura

Monolito modular con worker desacoplado:

```
Frontend (React + Leaflet)
        ↓ REST + GeoJSON
Backend (FastAPI) ── módulos: auth · lotes · ingesta · diagnóstico · reportes
        ↓ Celery / Redis
Worker GIS (Rasterio · NumPy · GDAL · GeoPandas · Shapely)
        ↓
PostgreSQL + PostGIS  ·  MinIO
```

## Configuración del Entorno

### 1. Configuración Inicial (Solo la primera vez)

Estos comandos se ejecutan una única vez al configurar el proyecto por primera vez en tu equipo:

**Backend & Servicios:**
```bash
# Crear el archivo de variables de entorno local
cp .env.example .env
```

**Frontend:**
```bash
# Instalar las librerías del cliente de desarrollo
cd frontend
npm install
cd ..
```

---

### 2. Uso Diario (Levantar el sistema para trabajar)

Ejecuta estos comandos en tu día a día para ingresar al sistema:

**Paso 1: Levantar servicios de fondo (Docker)**
En una terminal en la raíz del proyecto, ejecuta:
```bash
docker compose up
```
*(O `docker compose up -d` para correr en segundo plano y liberar la terminal).*

**Paso 2: Levantar el servidor del frontend**
En otra terminal, corre la interfaz web:
```bash
cd frontend
npm run dev
```
Acceso web en: [http://localhost:5173](http://localhost:5173) (hace proxy automático a la API en el puerto `8000`).

**Paso 3: Detener los servicios**
Para apagar todos los contenedores y liberar recursos cuando termines de trabajar:
```bash
docker compose down
```

---


### 3. Reconstrucción y Cambios (Cuando cambian dependencias o Dockerfiles)

Si agregas librerías nuevas o modificas archivos del sistema, usa estos comandos:

* **Si cambia `requirements.txt` o algún `Dockerfile`:**
  Reconstruye las imágenes de Docker:
  ```bash
  docker compose up --build
  ```
* **Si cambia el `package.json` en el frontend:**
  Actualiza los paquetes de Node:
  ```bash
  cd frontend
  npm install
  ```

---

### 4. Monitorear el Worker en Tiempo Real (Logs del análisis)

Para ver qué está haciendo exactamente el pipeline de análisis geoespacial (NDVI, vectorización, etc.) en tiempo real, abre otra terminal y ejecuta:

```bash
docker compose logs -f worker
```

---

### Servicios Disponibles:

| Servicio | URL |
|---|---|
| API + docs Swagger | <http://localhost:8000/docs> |
| MinIO console | <http://localhost:9001> (agronexo / agronexo123) |
| PostgreSQL | localhost:5432 (agronexo / agronexo) |


## Flujo de uso

1. Registrarse y loguearse (`/api/auth/registro`, `/api/auth/login`)
2. Crear un lote con su cultivo (`POST /api/lotes`)
3. Crear un vuelo y subir el GeoTIFF (`POST /api/ingesta/lotes/{id}/vuelos/{id}/upload`)
4. Solicitar análisis (`POST /api/ingesta/vuelos/{id}/analizar?indice=ndvi`)
5. Consultar progreso (`GET /api/ingesta/analisis/{id}/estado`)
6. Ver diagnóstico (`GET /api/diagnostico/analisis/{id}`)
7. Descargar GeoJSON de zonas (`GET /api/reportes/analisis/{id}/geojson`)

Todo el flujo también está disponible desde la interfaz web.

## Estructura del proyecto

```
backend/app/
├── auth/          # JWT, registro, login, multi-tenencia
├── lotes/         # CRUD lotes, vuelos, historial (modelos PostGIS)
├── ingesta/       # Upload, validación GeoTIFF, encolado
├── diagnostico/   # Motor de reglas agronómicas
└── reportes/      # Exportación de resultados

worker/
├── tasks.py       # Tarea Celery que orquesta el pipeline
└── pipeline/
    ├── lectura.py        # 1. Rasterio, bandas, nodata
    ├── indices.py        # 2. NDVI, NDRE, SAVI, ExG (NumPy)
    ├── clasificacion.py  # 3. Umbrales + Otsu
    ├── vectorizacion.py  # 4. Píxeles → polígonos
    ├── simplificacion.py # 5. Douglas-Peucker, filtrado, zonificación
    └── exportacion.py    # 6. GeoJSON a MinIO

frontend/src/
├── api/client.js               # Cliente REST con JWT
├── pages/Login.jsx
├── pages/Dashboard.jsx         # Flujo completo con polling
└── components/MapaResultados.jsx  # Leaflet + GeoJSON
```

## Probar el pipeline con datos

Para probar sin dron, descargar una escena Sentinel-2 desde el Copernicus Browser
(<https://browser.dataspace.copernicus.eu>), recortar un área agrícola y exportar
como GeoTIFF con bandas B4 (Red) y B8 (NIR). El mapeo de bandas se ajusta en
`worker/pipeline/lectura.py`.

## Pendientes conocidos (deuda asumida)

- Migraciones con Alembic (hoy `create_all` en startup)
- Reporte PDF con WeasyPrint (módulo reportes tiene solo GeoJSON)
- Exportación Shapefile comprimido para maquinaria
- Umbrales de clasificación calibrados con criterio agronómico real
- Tests automatizados
- Integración LLM en el módulo de diagnóstico (decisión diferida)
