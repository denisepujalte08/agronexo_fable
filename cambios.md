# Historial de Modificaciones Realizadas

Este archivo registra todos los cambios y configuraciones realizados en el proyecto para resolver los problemas de ejecución en el entorno local (Docker/Windows).

---

## 1. Exclusión de caché de Python en Docker
* **Archivos creados:**
  * [backend/.dockerignore](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/backend/.dockerignore)
  * [worker/.dockerignore](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/worker/.dockerignore)
* **Motivo:** Evita que los archivos compilados locales (`__pycache__` y `.pyc`) generados por Windows se suban al contexto de Docker, previniendo errores de bloqueo de archivos durante la construcción.

---

## 2. Visibilidad del proceso en la consola del Worker
* **Archivo modificado:** [worker/tasks.py](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/worker/tasks.py)
* **Motivo:** Se incorporaron mensajes de registro (`logger.info`) detallados para cada etapa del pipeline (desde la Etapa 1 a la Etapa 6) para que puedas ver el avance en tiempo real al ejecutar:
  ```bash
  docker compose logs -f worker
  ```

---

## 3. Incremento del límite de tamaño de archivo (de 1 GB a 5 GB)
* **Archivo modificado:** [backend/app/ingesta/router.py](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/backend/app/ingesta/router.py)
* **Motivo:** Se aumentó la constante `TAMANO_MAXIMO` de 1 GB a 5 GB (y se actualizó el mensaje de error de excepción 413) para permitir la ingesta de mapas ortomosaicos pesados.

---

## 4. Submuestreo inteligente para evitar falta de memoria (OOM / SIGKILL)
* **Archivo modificado:** [worker/pipeline/lectura.py](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/worker/pipeline/lectura.py)
* **Motivo:** Los mapas grandes superaban el límite de RAM de Docker en Windows y provocaban el cierre del worker (`signal 9`). Ahora, si el ancho o alto de la imagen supera los 3000 píxeles, la imagen se lee aplicando un redimensionamiento bilineal, reduciendo el consumo de RAM en un ~90% sin perder georreferenciación.

---

## 5. Corrección de la base de datos de proyección de coordenadas (ProjError)
* **Archivo modificado:** [.env](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/.env)
* **Motivo:** Se añadió la variable de entorno `PROJ_LIB=/usr/share/proj`. 
  * **¿Qué hace?** `PROJ` es la biblioteca del sistema que gestiona las proyecciones cartográficas y transformaciones de coordenadas (necesaria para pasar de latitud/longitud a metros y calcular hectáreas). `PROJ_LIB` apunta a la ubicación exacta de la base de datos de sistemas de referencia (`proj.db`) dentro del contenedor.
  * **Solución:** Resuelve el error `ProjError: Error creating Transformer from CRS` en la Etapa 5, evitando que las distintas librerías de Python (rasterio, fiona, pyproj) entren en conflicto de rutas al buscar la base de datos de proyecciones.


---

## 6. Organización y mejora del archivo README
* **Archivo modificado:** [README.md](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/README.md)
* **Motivo:** Se reestructuraron las instrucciones para agrupar de forma lógica los comandos (Configuración inicial, Uso diario para levantar el entorno, Reconstrucción por cambios de dependencias y Logs). También se añadió explícitamente el **Paso 3** para indicar cómo detener el entorno de forma segura con `docker compose down`.

---

## 7. Limpieza del CRS del GeoTIFF para evitar fallos de proyección
* **Archivo modificado:** [worker/pipeline/simplificacion.py](file:///c:/Users/pujal/OneDrive/Desktop/UTN%20VIRTUAL/2026/Proyecto/sist_agronexo/agronexo/worker/pipeline/simplificacion.py)
* **Motivo:** El GeoTIFF cargado contenía claves de coordenadas personalizadas (geokeys de EPSG:3857) que entraban en conflicto con la base de datos de proyección al intentar estimar la zona UTM. Se limpió el objeto CRS convirtiéndolo a un string de código estándar (`"EPSG:3857"`) si existe en el archivo, lo que permite que `pyproj` resuelva la transformación sin colgarse con un `ProjError`.


