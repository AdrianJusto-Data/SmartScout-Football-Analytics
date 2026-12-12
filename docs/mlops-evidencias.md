# MLOps — Evidencia reproducible de SmartScout

La entrega continúa siendo la versión local 1.0.1. Este anexo no altera el dashboard, sus datos, los modelos ni el alcance científico: hace verificable la evaluación existente.

## Reproducir desde una instalación limpia

En Windows x64 con CPython 3.13, desde la raíz del repositorio:

```bat
install.bat --no-pause
.venv\Scripts\python.exe scripts\evaluate_demo.py --out runs\demo
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

El segundo comando ejecuta el ajuste de normalización/redundancia de M2–M4 en la cohorte de entrenamiento, inferencia batch para el holdout ficticio y el smoke real de fit/predict del M8 ilustrativo. No entrena un predictor de rendimiento ni recupera el dataset privado. La aplicación Dash proporciona interacción local, no API pública de predicción.

## Evidencias inspeccionables

| Elemento | Ruta / evidencia |
|---|---|
| Ficha y limitaciones | [Model card](model-card.md) |
| Registro de artefactos, huellas SHA-256 de texto canónico (LF) y firmas | [Registry](../models/registry.json) |
| Notebook ejecutado | [Análisis de caso](../notebooks/01_scouting_evidence.ipynb): salidas capturadas al ejecutar sus celdas Python; test de reproducción de salidas. |
| Ajuste e inferencia batch | [evaluate_demo.py](../scripts/evaluate_demo.py) |
| Quality gate Windows | [Workflow](../.github/workflows/mlops-evidence.yml), pruebas, lint acotado a scripts/tests y ejecución batch. |
| Tests | [test_evidence.py](../tests/test_evidence.py): identidad, registro, contrato, datos, pesos, logs, alerta y reproducibilidad del notebook. |
| QA de interfaz anterior | [Windows Edge y oráculos](https://github.com/AdrianJusto-Data/SmartScout-Football-Analytics/actions/runs/48977868036). |

## Artefactos y observabilidad del lote ficticio

La ejecución genera `report.json` (versiones, hashes, métricas de comparación Top 10, tamaños de cohortes y métricas de logs) e `inference.jsonl` (un evento JSON por ranking, nivel, mensaje, escenario, identidad ficticia, candidatos, umbral y duración). El resumen deriva el volumen, el total y media de candidatos y las alertas de esos eventos. El CI conserva los archivos como artefacto de ejecución.

El umbral de calidad es específico del fixture: si un Top 10 retorna menos de diez candidatos, el lote falla con salida 1 y registra una alerta ERROR. Existe prueba del umbral y de su persistencia y salida no nula. No se trata de alerta sobre rendimiento real ni de detección de drift. No hay registro de logs de usuarios o servicio de monitorización en producción.

Las pruebas y auditorías previas del proyecto de desarrollo se mantienen separadas. El dato histórico derivado se conserva de forma privada. Docker, distribución PyPI/Docker Hub, champion/challenger operativo, API de predicción y drift real quedan fuera del alcance actual; no se les atribuye crédito.
