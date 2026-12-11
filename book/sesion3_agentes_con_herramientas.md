# Sesión 3 — De herramientas a una skill analítica reproducible

## Pregunta guía

¿Cómo convertimos una función que entrena un modelo en una capacidad que un agente
pueda descubrir, ejecutar, comprobar y reutilizar con distintos datos?

En la sesión anterior construimos agentes capaces de razonar y llamar herramientas.
Ahora damos un paso de ingeniería: empaquetamos instrucciones, criterios y código en
una **skill**. Una herramienta ejecuta una acción; una skill añade el conocimiento
operativo necesario para decidir cuándo usarla, qué entradas aceptar, cómo validar el
resultado y qué evidencia entregar.

## Resultados de aprendizaje

Al finalizar la sesión, el estudiante podrá:

1. Distinguir prompt, herramienta, agente y skill.
2. Diseñar una skill desde un contrato verificable.
3. Implementar una skill de regresión que funcione con varios datasets.
4. Comparar un baseline, Ridge y Random Forest con MAE, RMSE y R².
5. Reconocer fuga de información, identificadores espurios y particiones temporales.

## Caso conductor: `regression-modeler`

La skill recibe un archivo CSV, la variable objetivo y la estrategia de partición.
Después valida el esquema, construye un preprocesamiento reproducible, compara tres
modelos y genera dos artefactos: `regression-report.json` y `model-card.md`.

Se prueba con tres problemas públicos que obligan a revisar supuestos diferentes:

| Dataset | Objetivo | Riesgo didáctico principal |
|---|---|---|
| Auto MPG | `mpg` | variables categóricas y posibles identificadores |
| Concrete Strength | `strength` | escalas distintas y relaciones no lineales |
| Bike Sharing | `cnt` | orden temporal y variables que filtran el objetivo |

La selección del modelo se hace con validación cruzada sobre entrenamiento. El
conjunto de prueba queda reservado para estimar desempeño final. El mejor modelo no
es necesariamente el más complejo: gana el que tenga menor MAE de validación.

## Anatomía mínima de la skill

```text
regression-modeler/
├── SKILL.md
├── references/
│   └── datasets.md
└── scripts/
    └── train_regression.py
```

`SKILL.md` define el propósito, las condiciones de uso, el flujo y los criterios de
calidad. `references/` contiene conocimiento estable que se carga cuando hace falta.
`scripts/` contiene la ejecución determinista. Separar estas piezas reduce la
ambigüedad y permite probar la capacidad sin depender de una conversación específica.

## Secuencia de la sesión — 180 minutos

| Tiempo | Actividad | Evidencia |
|---:|---|---|
| 0–20 | Puente de agente con herramientas a skill | mapa conceptual |
| 20–45 | Contrato y estructura de una skill | borrador de `SKILL.md` |
| 45–80 | Construcción guiada del pipeline | primera ejecución válida |
| 80–90 | Pausa | — |
| 90–130 | Pruebas con tres datasets | tabla comparativa |
| 130–160 | Diagnóstico de fuga y partición temporal | advertencias justificadas |
| 160–180 | Revisión cruzada y cierre | model card y retroalimentación |

## Criterios de calidad

Una entrega satisfactoria no se limita a obtener un R² alto. Debe:

- declarar explícitamente objetivo y variables excluidas;
- conservar un conjunto de prueba independiente;
- reportar MAE, RMSE y R² con interpretación;
- comparar contra un baseline ingenuo;
- advertir riesgos de fuga, identificadores y temporalidad;
- producir artefactos legibles y reproducibles.

## Continuidad hacia la sesión 4

En esta sesión escribimos una skill de manera deliberada. En la siguiente diseñaremos
una **metaskill**: una skill que entrevista al usuario, le pide a Qwen una especificación
estructurada, valida el resultado y crea de forma segura el esqueleto de nuevas skills.
