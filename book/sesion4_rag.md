# Sesión 4 — Metaskills con Qwen local

## Pregunta guía

¿Cómo puede un modelo local ayudarnos a construir nuevas skills sin convertir la
generación de código en una operación opaca o insegura?

Una metaskill automatiza parte del proceso de autoría de skills. No reemplaza el
criterio humano: transforma una necesidad en una especificación estructurada, aplica
reglas deterministas, crea archivos dentro de un destino permitido y entrega un
reporte de validación para revisión.

## Resultados de aprendizaje

Al finalizar la sesión, el estudiante podrá:

1. Explicar qué es una metaskill y cuándo resulta útil.
2. Consumir Qwen mediante la API local de Ollama.
3. Pedir salida estructurada y validarla con un esquema tipado.
4. Separar generación probabilística de controles deterministas.
5. Evaluar una skill generada antes de aceptarla o ejecutarla.

## Arquitectura de `qwen-skill-builder`

```text
necesidad del usuario
        ↓
brief estructurado
        ↓
Qwen local vía Ollama
        ↓
respuesta JSON validada
        ↓
reglas de seguridad y escritura atómica
        ↓
SKILL.md + references/ + validation-report.md
        ↓
revisión humana
```

La salida del modelo nunca se escribe directamente. Primero debe cumplir un esquema:
nombre seguro, descripción, disparadores, pasos, entradas, salidas y referencias.
Además, la primera versión de la metaskill solo permite referencias Markdown; no
genera scripts ejecutables. Esta restricción hace visible un principio general de
agentes confiables: la autonomía debe crecer junto con la evaluación y los límites.

## El papel de Qwen y Ollama

Ollama expone un servicio local y administra los pesos del modelo. Qwen propone la
especificación semántica de la skill. Python aplica los controles: normaliza el nombre,
restringe el directorio de salida, evita sobrescrituras y valida cada campo. Para que
la práctica sea reproducible aun sin modelo, existe un modo `fixture` determinista;
el modo `ollama` es la prueba de integración local.

## Secuencia de la sesión — 180 minutos

| Tiempo | Actividad | Evidencia |
|---:|---|---|
| 0–20 | Retrospectiva de la skill de regresión | criterios transferibles |
| 20–50 | Diseño del brief y del esquema de salida | contrato de la metaskill |
| 50–80 | Qwen, Ollama y salida estructurada | respuesta JSON válida |
| 80–90 | Pausa | — |
| 90–125 | Construcción guiada de la metaskill | skill generada con fixture |
| 125–150 | Integración con Qwen local | skill generada con Ollama |
| 150–170 | Pruebas adversariales y revisión por pares | reporte de validación |
| 170–180 | Puente conceptual hacia RAG | mapa de conocimiento |

## Evaluar antes de confiar

La revisión debe comprobar, como mínimo:

- que el nombre y la descripción permiten descubrir la skill;
- que los pasos son observables y verificables;
- que entradas, salidas y casos de error están declarados;
- que no hay rutas fuera del directorio autorizado;
- que una segunda ejecución no sobrescribe trabajo existente;
- que el contenido generado no se ejecuta automáticamente.

## De `references/` a RAG

Una carpeta `references/` empaqueta conocimiento pequeño, estable y versionado junto
con la skill. RAG resuelve otro problema: buscar dinámicamente en colecciones más
grandes o cambiantes. Ambos patrones aportan contexto externo, pero difieren en
escala, actualización y mecanismo de recuperación. Esta distinción prepara la sesión
5, donde construiremos el sistema RAG completo.
