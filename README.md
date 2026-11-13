# Modelos Multiagentes · material docente

Repositorio fuente del Seminario Electivo de Modelos Multiagentes de la Maestría en Inteligencia de Negocios de la Universidad Externado de Colombia.

## Primer bloque renovado

- presentaciones RevealJS con el estándar visual de Deep Learning;
- notebooks reproducibles con Ollama y respaldo offline;
- diagnóstico, laboratorios y plantillas de trabajo;
- publicación selectiva mediante `release.json`;
- paquete de materiales y actividades para Google Classroom.

## Inicio rápido

```powershell
powershell -ExecutionPolicy Bypass -File scripts/setup.ps1
.venv\Scripts\python.exe scripts/check_env.py
quarto preview
```

Para construir una vista previa que incluya borradores:

```powershell
.venv\Scripts\python.exe scripts/build_release_site.py --include-drafts --clean --render-quarto
```

Las soluciones docentes y las respuestas modelo no deben incluirse en `release.json`.
