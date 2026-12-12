# SmartScout 1.0.1 — Ficha de modelos

## Uso previsto
SmartScout apoya el scouting mediante similitud estadística y escenarios exploratorios. No es un modelo de predicción del éxito de un fichaje ni una herramienta de valoración económica. La aplicación funciona exclusivamente en local; todas las entradas distribuidas son ficticias.

## Registro y versiones

| Modelo | Versión | Método y alcance |
|---|---|---|
| M1 | 1.0.1 | Baseline histórico congelado; contrato propio, demo independiente. |
| M2 | 1.0.1 | Baseline experimental OD003: coseno con normalización global. |
| M3 | 1.0.1 | Cohorte posicional y pesos por redundancia con regularización experimental. |
| M4 | 1.0.1 | Cohorte posicional y 13 pesos relativos configurables. |
| M8 | 1.0.1 | KMeans ilustrativo: ajuste y asignación sintéticos, no validación sobre jugadores reales. |
| M14/M16 | 1.0.1 | Reglas multicriterio y adecuación táctica declarada; demostración ficticia. |
| M11–M13 | Investigación | Sin modelos entrenados ni activación real distribuida. |

El [registro local de modelos en código](../models/registry.json) identifica los artefactos OD003 y M8 mediante ruta, versión y SHA-256 del texto fuente con finales LF canónicos, y documenta sus firmas. El script reproducible verifica esos hashes antes de ejecutarlos. M2 es la primera referencia del contrato experimental OD003; M1 permanece separado. M2–M4 ajustan la transformación durante cada consulta; no se distribuyen pesos entrenados serializados. M8 se ajusta en memoria en la prueba de ejemplo. No hay champion en producción ni promoción automática.

## Datos, ajuste e inferencia

- Evaluación histórica privada: 2.690 perfiles derivan de eventos Wyscout 2017/18 en cinco ligas. Se aceptaron 2.832.753 de 3.071.395 eventos. 1.914 perfiles elegibles; entrenamiento Italia, Francia y Alemania, holdout Inglaterra y España.
- Entrada OD003: identidad canónica, familia DF/MD/FW, 10 frecuencias por 100 eventos aceptados y tres ratios; actividad mínima de 250 eventos y denominadores de tiros y pases positivos. M4 requiere pesos finitos no negativos y al menos tres variables no constantes activas.
- Salida: Top K de identidades distintas de la referencia, restringidas al conjunto de entrenamiento, ordenadas por coseno en [0,1]. Un coseno alto no equivale a probabilidad de éxito.
- M8: matriz finita de 13 columnas, StandardScaler y KMeans con semilla 42; devuelve etiquetas de grupo arbitrarias, no roles reales certificados.

## Métricas históricas verificadas en el proyecto de desarrollo

785 consultas holdout, 3.140 rankings y 5.645 contrastes numéricos acotados. Coincidencias medias Top 10 (M2/M3; M3/M4 uniforme; M4 uniforme/personalizado): DF 57,35 %; 94,26 %; 86,78 %. MD 53,26 %; 94,21 %; 84,21 %. FW 63,04 %; 93,80 %; 85,15 %. Son medidas de sensibilidad y consistencia, no precisión ni superioridad deportiva. M3 combina cambio de cohorte y ponderación.

La [ejecución reproducible pública](../notebooks/01_scouting_evidence.ipynb) utiliza 60 perfiles totalmente ficticios, 36 de entrenamiento y 24 de holdout, con cuatro configuraciones: 96 rankings y 960 candidatos. Los resultados sintéticos no sustituyen la evaluación histórica.

## Limitaciones y actualización

No se imputan minutos, resultados futuros, precios ni atributos ausentes. Persisten limitaciones documentadas en [Metodología y calidad de datos](metodologia-datos.md). Se excluye la distribución del dataset privado. No existe un servicio remoto ni monitorización de drift real.

Estrategia de actualización manual: ante una nueva versión de datos con derechos y trazabilidad acreditados, registrar versión y hash; validar esquema, denominadores e identidad; repetir el ajuste exclusivamente en entrenamiento, conservar un holdout separado por liga/temporada y repetir los tests de contrato, comparación numérica y sensibilidad. Para M8 se reajustan StandardScaler y KMeans solo con el nuevo entrenamiento y se revisa estabilidad antes de aceptar el sucesor. Registrar las comparaciones y limitaciones; si falla un control, mantener la versión anterior. No se reentrena automáticamente ni se cambia el baseline sin revisión. Este procedimiento no implica que haya una nueva fuente autorizada.
