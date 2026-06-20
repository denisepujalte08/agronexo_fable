# Informe de Diferencias: Diseño vs. Implementación (AgroNexo)

Este documento detalla las discrepancias entre la arquitectura y stack técnico definidos en [Arquitectura.md](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/Arquitectura.md), [Arquitectura_Modulos_y_Responsabilidades.md](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/Arquitectura_Modulos_y_Responsabilidades.md) y [Stack_Tecnologico.md](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/Stack_Tecnologico.md) en comparación con el código real actualmente implementado en el proyecto.

---

## 1. Estructura de Directorios y Ubicación del Backend

### Ubicación de la carpeta de la aplicación backend
*   **Según Documentación:** La carpeta del backend (`app/`) se propone directamente en la raíz del repositorio (`agronexo/app/`).
*   **En el Proyecto Real:** La aplicación backend está anidada dentro de una subcarpeta `backend`, quedando estructurada como `backend/app/`. Esto aísla mejor la configuración del contenedor de Docker del backend, pero difiere del esquema gráfico de la documentación.

### Centralización de modelos de datos (`models/`)
*   **Según Documentación:** Se propone la carpeta `app/models/` para contener `base.py` (Base declarativa de SQLAlchemy) y `database.py` (Gestión de la sesión).
*   **En el Proyecto Real:**
    *   La carpeta `backend/app/models/` existe pero está completamente vacía.
    *   El archivo [database.py](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/backend/app/database.py) está ubicado directamente en la raíz de `app/` y contiene la declaración de la clase `Base`.
    *   Los modelos relacionales de SQLAlchemy se encuentran descentralizados en las carpetas de sus respectivos módulos:
        *   Los modelos de lotes, vuelos, análisis y zonas clasificadas están en [lotes/models.py](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/backend/app/lotes/models.py).
        *   El modelo de usuario está en [auth/models.py](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/backend/app/auth/models.py).

---

## 2. Arquitectura de Archivos Interna de los Módulos (Backend)

En el documento de módulos se propone una estructura de archivos homogénea por módulo (ej. `router.py`, `schemas.py`, `service.py`), pero la implementación real es más compacta y combina responsabilidades:

### Módulo de Diagnóstico
*   **Según Documentación:** Propone `router.py`, `schemas.py`, `service.py` y `reglas.py`.
*   **En el Proyecto Real:** No existen `schemas.py` ni `service.py`. La lógica de consulta y estructuración de la respuesta se encuentra directamente en el enrutador [diagnostico/router.py](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/backend/app/diagnostico/router.py).

### Módulo de Ingesta y Validación
*   **Según Documentación:** Propone `router.py`, `schemas.py`, `service.py` y `validators.py`.
*   **En el Proyecto Real:** No existen `schemas.py` ni `service.py`. En su lugar, se implementó un archivo [ingesta/storage.py](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/backend/app/ingesta/storage.py) para aislar la lógica de subida a MinIO/S3, que no estaba originalmente planificado en la propuesta de archivos.

### Módulo de Reportes
*   **Según Documentación:** Propone `router.py`, `schemas.py`, `service.py` y la carpeta `templates/`.
*   **En el Proyecto Real:** Únicamente existe [reportes/router.py](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/backend/app/reportes/router.py). Los archivos de schemas, service y templates no existen.

---

## 3. Cobertura de Requisitos Funcionales en el Módulo de Reportes

Esta es la discrepancia funcional más importante del backend (asumida como deuda técnica en el archivo [README.md](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/README.md)):

*   **Según Documentación:** El módulo debe encargarse de:
    *   **RFSA-01:** Exportar prescripciones compatibles con maquinaria (Shapefiles comprimidos en `.zip`).
    *   **RFSA-02:** Generar Órdenes de Trabajo con dosis y restricciones ambientales.
    *   **RFSA-03:** Generar un Reporte Ejecutivo en formato PDF (usando WeasyPrint y templates HTML).
    *   **RFSA-04:** Certificar la aplicación real contrastando el log de la maquinaria contra la prescripción.
*   **En el Proyecto Real:**
    *   El módulo de reportes está limitado a un único endpoint (`GET /api/reportes/analisis/{analisis_id}/geojson`) que devuelve una URL de descarga del archivo GeoJSON crudo con las zonas vectorizadas.
    *   **No existe** generación de PDFs (WeasyPrint está en `requirements.txt` pero no tiene integraciones ni plantillas).
    *   **No existe** exportación a formato Shapefile `.zip` compatible con maquinaria (la vectorización se genera en GeoJSON).
    *   **No están implementadas** las órdenes de trabajo (RFSA-02) ni la certificación de aplicación (RFSA-04).

---

## 4. Diferencias en el Worker GIS (Procesamiento)

### Utilidad de proyección de coordenadas (`crs.py`)
*   **Según Documentación:** Propone un archivo de utilidades `worker/utils/crs.py` dedicado a gestionar las reproyecciones cartográficas.
*   **En el Proyecto Real:** `worker/utils/crs.py` no existe. La lógica de reproyección cartográfica del CRS origen a un CRS métrico local se calcula directamente en la Etapa 5 mediante la llamada `gdf.to_crs(gdf.estimate_utm_crs())` dentro de [worker/pipeline/simplificacion.py](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/worker/pipeline/simplificacion.py).

### Módulo de persistencia del worker
*   **Según Documentación:** La estructura del worker propuesta no incluía utilidades de base de datos exclusivas dentro del worker.
*   **En el Proyecto Real:** Se implementó el archivo [worker/utils/db.py](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/worker/utils/db.py) para aislar las operaciones directas de escritura en PostgreSQL/PostGIS (actualizar estados de análisis y guardar las zonas georreferenciadas resultantes de la vectorización).

### Mitigación de errores OOM (Memoria) y ProjError
*   **Según Documentación:** No se especifican límites de consumo de memoria ni configuraciones especiales del sistema para transformaciones.
*   **En el Proyecto Real (según cambios en cambios.md):**
    *   Se implementó un submuestreo inteligente (downsampling bilineal) en [lectura.py](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/worker/pipeline/lectura.py) para imágenes con un ancho/alto superior a 3000 píxeles a fin de evitar caídas del contenedor por falta de memoria (OOM).
    *   Se configuró la variable de entorno `PROJ_LIB=/usr/share/proj` en [.env](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/.env) para evitar fallos de proyección de coordenadas (`ProjError`) dentro de los contenedores Docker en Windows.
    *   Se añadió un saneamiento del CRS en [simplificacion.py](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/worker/pipeline/simplificacion.py) para forzar códigos de coordenadas estándar y evitar fallos por geokeys personalizadas en los archivos GeoTIFF.

---

## 5. Diseño Estético y Tecnologías del Frontend

### Estilo e interfaz visual (Tailwind CSS)
*   **Según Documentación:** El documento de Stack Tecnológico y las pautas estéticas indican que el frontend utiliza **Tailwind CSS** para construir componentes rápidos y un diseño visual responsivo.
*   **En el Proyecto Real:**
    *   Tailwind CSS **no está instalado** (no figura en la lista de dependencias de [package.json](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/frontend/package.json)).
    *   Todo el diseño de la aplicación está construido con estilos CSS tradicionales (Vanilla CSS) a través del archivo [styles.css](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/frontend/src/styles.css).

### Ruteo de la aplicación
*   **Según Documentación:** Se especifica el uso de enrutado para la navegación del frontend.
*   **En el Proyecto Real:** No se utiliza ninguna librería de enrutamiento (como React Router). La interfaz hace una alternancia simple de pantallas (`Login` y `Dashboard`) mediante el uso del estado de React (`logueado`) en [App.jsx](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/frontend/src/App.jsx).
