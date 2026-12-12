# SmartScout · Football Analytics

[English](README_EN.md)

**Scouting basado en datos | Python · Machine Learning · Plotly Dash**

**SmartScout 1.0** · Aplicación local de analítica futbolística con demostración interactiva y evaluación científica documentada.

Herramienta de apoyo al scouting que identifica perfiles futbolísticos estadísticamente comparables mediante similitud coseno, normalización y ponderaciones configurables. Proyecto de Fin de Máster y portafolio de analítica de datos de Adrian Justo Carballal.

![Python](https://img.shields.io/badge/Python-3.13.x-3776AB?logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Scientific%20computing-013243?logo=numpy)
![Dash](https://img.shields.io/badge/Plotly-Dash-3D4E81?logo=plotly)
![GitHub Actions](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)
![Estado](https://img.shields.io/badge/Versi%C3%B3n-1.0-blue)

[Portfolio](https://adrianjusto-data.github.io/) · [LinkedIn](https://www.linkedin.com/in/adrian-justo-carballal/)

## Inicio rápido

1. Extrae el ZIP en Windows x64 e instala [Python 3.13 de 64 bits](https://www.python.org/downloads/windows/) si aún no lo tienes.
2. Haz doble clic en **`Abrir-SmartScout.bat`**. La primera ejecución prepara las dependencias; las siguientes reutilizan el entorno.
3. SmartScout abre el navegador automáticamente. Puedes empezar por Scouting V2 y navegar por los demás módulos.

No requiere cuenta, hosting, datos externos ni configuración manual del puerto. La muestra usa perfiles ficticios para permitir una distribución reproducible respetando la privacidad de los datos históricos.

## Qué responde SmartScout

- ¿Qué jugadores presentan un perfil estadístico similar al de una referencia?
- ¿Cómo cambia el ranking al introducir criterios posicionales y ponderaciones?
- ¿Qué diferencias de actividad y precisión existen entre dos perfiles?
- ¿Cómo afectan la calidad de datos y las decisiones metodológicas a las recomendaciones?

## Vistazo al producto

Capturas facilitadas por el autor: perfiles ficticios. Se muestran los módulos profesionales con sus resultados de ejemplo, en modo oscuro y claro.

### Comparador
![Comparador de jugadores](docs/screenshots/comparador.webp)

### Recomendaciones
![Recomendaciones de fichaje](docs/screenshots/recomendaciones.webp)

### Ficha de jugador
![Ficha de jugador](docs/screenshots/ficha-jugador.webp)

### Cross-section
![Cross-section](docs/screenshots/cross-section.webp)

### Centro de decisión deportiva
![Scouting V2](docs/screenshots/scouting-v2.webp)

Las imágenes muestran el diseño de referencia de los módulos. El laboratorio M2–M4 se encuentra en Scouting V2 y utiliza el motor numérico del estudio con perfiles ficticios.

## Resultados y escala

| Indicador | Resultado verificado al 11/12/2026 |
|---|---:|
| Eventos de entrada | 3.071.395 |
| Eventos aceptados | 2.832.753 |
| Perfiles derivados | 2.690 |
| Perfiles elegibles en evaluación experimental | 1.914 |
| Consultas holdout de la evaluación | 785 |
| Rankings experimentales | 3.140 |
| Comparaciones modelo-puntuación mediante oráculos escalares acotados | 5.645 |
| Métodos de prueba canónicos aceptados (proyecto de desarrollo) | 240 |

Las 5.645 comparaciones corresponden a M2 (3.387), M3 (1.129) y M4 (1.129); no equivalen a jugadores únicos ni a métodos de prueba. Los oráculos comparten preparación de datos y cubren consultas acotadas. Las cifras documentan la evaluación científica y los controles de componentes. De los 240 métodos, 39 corresponden a extensiones sintéticas y de interfaz (35 científicos y 4 de interfaz).

## Fuentes de datos

**El dataset derivado se conserva de forma privada; no se incluye en el repositorio público.**

SmartScout se desarrolló a partir de un estudio histórico de eventos futbolísticos de cinco grandes ligas europeas, con datos Wyscout de la temporada 2017/18. La demostración profesional utiliza perfiles ficticios para mostrar los algoritmos y las herramientas de scouting sin redistribuir la base histórica.

Referencia científica: Pappalardo et al. (2019), [A public data set of spatio-temporal match events in soccer competitions](https://doi.org/10.1038/s41597-019-0247-7). La edición privada conserva metadatos de atribución y controles de integridad. La licencia MIT se aplica al código; los datos de terceros se rigen por sus propias condiciones. Consulta la [metodología y calidad de datos](docs/metodologia-datos.md) para el detalle técnico.

## Evolución respecto al proyecto inicial

| Bloque | Proyecto inicial | SmartScout 1.0 |
|---|---|---|
| Datos | Pipeline histórico y métricas de rendimiento | Dataset de eventos privado, control de exclusiones e identidad por jugador/equipo/temporada; 2.690 perfiles |
| Similitud | Comparación coseno y perfiles de rol | M1 conservado; M2 global, M3 posicional y M4 configurable, con 13 variables del estudio |
| Evaluación | Comparación exploratoria | Entrenamiento y holdout por ligas; 785 consultas, 3.140 rankings y 5.645 contrastes numéricos |
| Decisión deportiva | Priorización heurística | Centro de decisión configurable, desglose de contribuciones y exclusiones; M8, M14 y M16 ilustrativos |
| Entrega | Aplicación y scripts de análisis | Dos ediciones separadas, arranque local de un clic, lock con hashes y controles reproducibles |

**Prueba la diferencia:** desde Scouting V2, elige M2, M3 o M4, cambia un peso y observa cómo cambia el ranking. La edición privada permite aplicar los tres modelos a los perfiles históricos autorizados para evaluación.

## Arquitectura

```mermaid
flowchart LR
 A[Eventos Wyscout] --> B[ETL y controles de calidad]
 B --> C[Dataset derivado privado]
 C --> D[Features y preparación]
 D --> E[Similitud M2-M4]
 E --> F[Dashboard Dash]
 G[M1 histórico / demo sintética] --> H[Demo independiente]
```

## Modelos y metodología

| Modelo | Enfoque |
|---|---|
| M1 | Baseline histórico congelado, demostración separada |
| M2 | Similitud coseno con normalización global; interactivo en Scouting V2 |
| M3 | Comparación posicional y ponderación experimental por redundancia; interactivo |
| M4 | Comparación posicional con 13 pesos configurables; interactivo |

### Scouting V2 · Centro de decisión deportiva

| Modelo | Disponibilidad en la versión 1.0 |
|---|---|
| M8 | Arquetipos mediante clustering, demostración ficticia |
| M14 | Recomendación híbrida multicriterio, demostración ficticia |
| M16 | Compatibilidad con requisitos tácticos declarados, demostración ficticia |
| M11, M12, M13 | Investigación; sin activación real ni distribución de modelos entrenados |

Scouting V2 reúne el laboratorio M2–M4, ejecutado sobre 60 perfiles ficticios con el motor numérico del estudio, y los paneles M8, M14 y M16. El modo M1 permanece independiente para reproducir su baseline. M8, M14 y M16 ilustran las técnicas analíticas: no estiman rendimientos futuros, valores de mercado ni estabilidad de clusters sobre jugadores reales.

OD003 utiliza actividad por 100 eventos aceptados y ratios con denominadores válidos, no productividad por 90 minutos. Los minutos no verificados permanecen ausentes. La normalización experimental se ajusta con datos de entrenamiento; Italia, Francia y Alemania forman el entrenamiento, Inglaterra y España el holdout. Los modelos no predicen valor de mercado ni éxito de fichaje.

## Resultados comparativos

Coincidencia media del Top 10 de la evaluación experimental:

| Familia | M2/M3 | M3/M4 uniforme | M4 uniforme/personalizado |
|---|---:|---:|---:|
| Defensas | 57,35 % | 94,26 % | 86,78 % |
| Centrocampistas | 53,26 % | 94,21 % | 84,21 % |
| Delanteros | 63,04 % | 93,80 % | 85,15 % |

La coincidencia mide sensibilidad de rankings, no precisión de scouting. M3 combina cambios de cohorte y ponderación; su calibración sigue siendo experimental.

## Reproducibilidad y calidad

- ETL con controles de integridad, atribución y exclusiones.
- Dependencias fijadas y verificadas mediante hashes.
- Pruebas de componentes, oráculos numéricos y comprobaciones HTTP; evidencia focalizada de Scouting V2 y su aislamiento respecto a M1.
- Distribución Windows de la demo sintética con instalador y launcher local.

### Evaluación técnica reproducible (MLOps)

La aplicación ofrece inferencia interactiva local mediante Dash y un lote reproducible (**batch**) para los modelos existentes; no expone una API de predicción remota.

- [Ficha de modelos](docs/model-card.md): métricas, conjuntos de ajuste y holdout, firmas, limitaciones y actualización.
- [Registro versionado](models/registry.json): artefactos de modelo en código verificados por SHA-256.
- [Notebook de análisis ejecutado](notebooks/01_scouting_evidence.ipynb): evaluación ficticia, independiente del dataset privado.
- [Reproducción, comandos, tests y evidencias MLOps](docs/mlops-evidencias.md).

Tras instalar, ejecuta `.venv\Scripts\python.exe scripts\evaluate_demo.py --out runs\demo` para reproducir el ajuste y los rankings de ejemplo; genera un informe JSON y logs estructurados. Los tests se ejecutan con `.venv\Scripts\python.exe -m unittest discover -s tests -v`.

## Instalación y uso local (Windows)

**Requisitos:** Windows x64, CPython 3.13 x64 (cualquier revisión 3.13.x estándar) con lanzador `py` o `python` en PATH, y conexión a Internet para la primera instalación de dependencias.

| Archivo | Para qué sirve |
|---|---|
| **`Abrir-SmartScout.bat`** | Prepara el entorno si hace falta y abre Scouting V2 automáticamente. |
| `start-m1-demo.bat` | Abre la demostración independiente del baseline M1. |
| `install.bat` | Instalación o reparación manual con dependencias fijadas y hashes. |

Si el navegador no se abre, usa [Scouting V2](http://127.0.0.1:8050/scouting-v2) o [M1](http://127.0.0.1:8051/similitud). Mantén abierta la ventana del servidor; pulsa Ctrl+C para detenerlo. Si el puerto está ocupado, cierra primero la instancia anterior. Solo se escucha en la dirección local 127.0.0.1.

La validación histórica incluye instalación y HTTP en Windows, además de una comprobación focalizada de Scouting V2 en Linux (renderizado, puntuaciones ilustrativas y exclusiones, aislamiento de M1 y bloqueo de datos reales). No equivale a una certificación exhaustiva de todas las interacciones en navegador.

## Limitaciones

La evaluación histórica es descriptiva: no atribuye probabilidades de éxito de fichaje ni valor económico y no utiliza minutos sin validar. Los controles de exclusión, reconciliación y convenciones metodológicas se documentan en [Metodología y calidad de datos](docs/metodologia-datos.md).

## Competencias demostradas

Data engineering · Python · NumPy · Feature engineering · Machine Learning no supervisado · Data quality · Dash · Testing · CI/CD · Reproducibilidad · Football analytics.

## Evolución del proyecto

La arquitectura permite incorporar nuevas fuentes con derechos verificados, métricas ajustadas por exposición y validaciones longitudinales en futuras versiones. La versión 1.0 no requiere esas ampliaciones para su alcance actual.

## English summary

SmartScout is a football scouting analytics project built with Python, NumPy and Plotly Dash. It explores statistical player similarity through cosine similarity, positional cohorts and configurable feature weights. The development project has 240 accepted canonical test methods, including 39 incremental synthetic/component methods (35 science and 4 UI); these are not an integrated certification of the distributed demo. The local Windows demo uses fictional profiles; the historical Wyscout-derived evaluation dataset is not distributed here. The derived historical dataset is retained privately; the MIT code license does not extend to third-party data. Technical data-quality and provenance details are documented separately.

The study reports 2,690 derived profiles and 5,645 bounded model-score comparisons. Scouting V2 runs M2–M4 on fictional profiles, plus illustrative M8 clustering, M14 hybrid recommendation and M16 declared tactical-fit panels. M11–M13 remain research directions, not trained or validated real-data products. Exposure-adjusted per-90 metrics are not claimed.

On Windows x64 with CPython 3.13 x64, extract the ZIP and double-click `Abrir-SmartScout.bat`. Dependencies are installed on demand and the browser opens locally. Use `start-m1-demo.bat` for the independent M1 baseline. See the [English README](README_EN.md) for the full overview.

## Contacto profesional / Professional contact

**Manuel Adrian Justo Carballal** — Data Analytics & Football Analytics

- **Correo / Email:** [madrianjusto@gmail.com](mailto:madrianjusto@gmail.com)
- **LinkedIn:** [Adrian Justo Carballal](https://www.linkedin.com/in/adrian-justo-carballal/)
- **Portafolio / Portfolio:** [adrianjusto-data.github.io](https://adrianjusto-data.github.io/)
- **Disponibilidad:** abierto a oportunidades profesionales en Data Analytics, Business Intelligence y Football Analytics.
- **Availability:** open to professional opportunities in Data Analytics, Business Intelligence and Football Analytics.

Consulta [LICENSE](LICENSE) para las condiciones aplicables al proyecto. Los datos de terceros conservan sus propias condiciones.

*SmartScout 1.0 · Proyecto de Fin de Máster y portafolio de analítica futbolística.*
