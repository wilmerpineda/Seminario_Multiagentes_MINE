# Publicación del sitio

## Vista previa docente

```powershell
python scripts/build_release_site.py --include-drafts --clean --render-quarto
quarto preview --no-browser
```

## Liberación

1. Defina `release_date` en `release.json`.
2. Cambie el estado de la semana a `released`.
3. Ejecute `python scripts/validate_release.py`.
4. Construya con `python scripts/build_release_site.py --clean --render-quarto`.
5. Revise `_site` antes de publicar.

El workflow de GitHub Pages usa solamente material liberado. No utiliza `--include-drafts`.

## PDFs para Classroom

```powershell
powershell -ExecutionPolicy Bypass -File scripts/export_slides_pdf.ps1
```

Los PDFs se guardan en `output/pdf/` y pueden cargarse directamente en Classroom.
