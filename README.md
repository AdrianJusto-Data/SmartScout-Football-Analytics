# SmartScout · Football Analytics

[English](README_EN.md)

**Scouting basado en datos | Python · Machine Learning · Plotly Dash**

Herramienta de apoyo al scouting que identifica perfiles futbolísticos estadísticamente comparables mediante similitud coseno, normalización y ponderaciones configurables. Proyecto de Fin de Máster y portafolio de analítica de datos de Adrian Justo Carballal.

![Python](https://img.shields.io/badge/Python-3.13.5-3776AB?logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Scientific%20computing-013243?logo=numpy)
![Dash](https://img.shields.io/badge/Plotly-Dash-3D4E81?logo=plotly)
![GitHub Actions](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)
![Estado](https://img.shields.io/badge/Estado-Integraci%C3%B3n%20final-orange)

[Portfolio](https://adrianjusto-data.github.io/) · [LinkedIn](https://www.linkedin.com/in/adrian-justo-carballal/)

## Qué responde SmartScout

- ¿Qué jugadores presentan un perfil estadístico similar al de una referencia?
- ¿Cómo cambia el ranking al introducir criterios posicionales y ponderaciones?
- ¿Qué diferencias de actividad y precisión existen entre dos perfiles?
- ¿Cómo afectan la calidad de datos y las decisiones metodológicas a las recomendaciones?

## Vistazo al producto

Capturas sintéticas en modo oscuro nativo. M4 corresponde al candidato de desarrollo, no a una garantía de disponibilidad en la distribución M1.

### Inicio

![Inicio](docs/screenshots/home.png)

### Explorador

![Explorador](docs/screenshots/explorer.png)

### Ficha de jugador

![Ficha de jugador](docs/screenshots/profile.png)

### Comparador

![Comparador](docs/screenshots/compare.png)

### Similitud M1

![Similitud M1](docs/screenshots/similarity-M1.png)

### Ponderaciones M4 (candidato de desarrollo)

![Ponderaciones M4 (candidato de desarrollo)](docs/screenshots/weights-M4.png)

## Resultados y escala

| Indicador | Resultado verificado al 11/12/2026 |
|---|---:|
| Eventos de entrada | 3.071.395 |
| Eventos aceptados | 2.832.753 |
| Perfiles derivados | 2.690 |
| Perfiles elegibles en evaluación experimental | 1.914 |
| Consultas holdout del candidato | 785 |
| Rankings experimentales | 3.140 |
| Comparaciones modelo-puntuación mediante oráculos escalares acotados | 5.645 |
| Métodos de prueba canónicos aceptados (proyecto de desarrollo) | 240 |

Las 5.645 comparaciones corresponden a M2 (3.387), M3 (1.129) y M4 (1.129); no equivalen a jugadores únicos ni a métodos de prueba. Los oráculos comparten preparación de datos y cubren consultas acotadas. Las cifras describen evidencias de componentes y experimentos, no una certificación del producto integrado. De los 240 métodos, 39 son incrementales de OD008 (35 científicos y 4 de interfaz), aceptados en alcance sintético/de componentes; no implican integración ni certificación de la demo distribuida. Estado: integración final.

## Fuentes de datos

Datos de eventos Wyscout de cinco ligas europeas, con reconciliación parcial y atribución exacta de origen no verificada; persisten diez discrepancias de marcador. El dataset derivado se conserva de forma privada; no se incluye en el repositorio público. La versión histórica M1 se mantiene separada de OD003. La referencia bibliográfica candidata es Pappalardo et al. (2019), [DOI 10.1038/s41597-019-0247-7](https://doi.org/10.1038/s41597-019-0247-7). No se ha verificado la correspondencia exacta con la versión adquirida ni sus condiciones de uso. La licencia MIT cubre el código, no los datos de terceros. La demo distribuida utiliza exclusivamente perfiles ficticios; no se autoriza redistribución de los datos históricos.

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
| M2 | Similitud coseno con normalización global |
| M3 | Comparación posicional y ponderación experimental por redundancia |
| M4 | Comparación posicional con pesos configurables |

### Extensión experimental Scouting V2

| Modelo | Disponibilidad en el candidato |
|---|---|
| M8 | Arquetipos mediante clustering, demostración ficticia |
| M14 | Recomendación híbrida multicriterio, demostración ficticia |
| M16 | Compatibilidad con requisitos tácticos declarados, demostración ficticia |
| M11, M12, M13 | Investigación; sin activación real ni distribución de modelos entrenados |

Los paneles adicionales están integrados en la ruta experimental `/scouting-v2`, condicionada a la activación sintética explícita. El launcher M1 mantiene esa ruta deshabilitada. La aceptación funcional de la integración sigue pendiente; no se afirma estabilidad real de clusters ni capacidad predictiva o económica.

OD003 utiliza actividad por 100 eventos aceptados y ratios con denominadores válidos, no productividad por 90 minutos. Los minutos no verificados permanecen ausentes. La normalización experimental se ajusta con datos de entrenamiento; Italia, Francia y Alemania forman el entrenamiento, Inglaterra y España el holdout. Los modelos no predicen valor de mercado ni éxito de fichaje.

## Resultados comparativos

Coincidencia media del Top 10 del candidato experimental:

| Familia | M2/M3 | M3/M4 uniforme | M4 uniforme/personalizado |
|---|---:|---:|---:|
| Defensas | 57,35 % | 94,26 % | 86,78 % |
| Centrocampistas | 53,26 % | 94,21 % | 84,21 % |
| Delanteros | 63,04 % | 93,80 % | 85,15 % |

La coincidencia mide sensibilidad de rankings, no precisión de scouting. M3 combina cambios de cohorte y ponderación; su calibración sigue siendo experimental.

## Reproducibilidad y calidad

- ETL con controles de integridad, atribución y exclusiones.
- Dependencias fijadas y verificadas mediante hashes.
- Pruebas unitarias, integración HTTP, Edge y oráculos numéricos.
- Distribución Windows de la demo sintética con instalador y launcher local.

## Instalación y uso de la demo sintética (Windows)

Requisitos: Windows x64, Python 3.13.5 x64 con lanzador `py` y conexión a Internet para instalar dependencias.

1. Descarga el ZIP de este repositorio y extrae su contenido.
2. Ejecuta `install.bat` desde la carpeta extraída.
3. Una vez completada la instalación, ejecuta `start-m1-demo.bat`.
4. Abre http://127.0.0.1:8051/similitud si el navegador no se abre automáticamente.

Para explorar M8, M14 y M16, ejecuta `start-scouting-v2-demo.bat` después de instalar las dependencias y abre http://127.0.0.1:8050/scouting-v2 si es necesario. Este launcher activa exclusivamente la demostración ficticia de Scouting V2; su validación funcional está pendiente.

La demo usa perfiles ficticios, no requiere el dataset privado y se ejecuta únicamente en el equipo local. La instalación de dependencias y la inicialización HTTP del candidato han sido verificadas en Windows mediante GitHub Actions en el repositorio de desarrollo privado. La regresión del candidato sin fondos gráficos de procedencia no acreditada también ha superado la validación Windows del candidato de desarrollo. Estas pruebas HTTP no acreditan por sí solas la interacción completa en navegador. La galería incluye M1 y el panel de ponderaciones M4 de un candidato de desarrollo separado. Existen evidencias de interacción sintética M2–M4 en ese candidato; no certifican que todos los modelos estén habilitados en esta distribución. 

## Limitaciones

Se excluyeron 238.642 eventos (7,77 %); 226.039 no se asignaron a perfiles. Persisten diez discrepancias de marcador, una convención de autogoles provisional y una atribución de asistencias provisional. OD003 está aceptado únicamente para evaluación descriptiva privada controlada. No se afirma que la similitud demuestre infravaloración económica, rendimiento futuro o superioridad predictiva. No se inventan minutos ni denominadores.

## Competencias demostradas

Data engineering · Python · NumPy · Feature engineering · Machine Learning no supervisado · Data quality · Dash · Testing · CI/CD · Reproducibilidad · Football analytics.

## English summary

SmartScout is a football scouting analytics project built with Python, NumPy and Plotly Dash. It explores statistical player similarity through cosine similarity, positional cohorts and configurable feature weights. The development project has 240 accepted canonical test methods, including 39 incremental synthetic/component methods (35 science and 4 UI); these are not an integrated certification of the distributed demo. The local Windows demo uses fictional profiles; the historical Wyscout-derived evaluation dataset is not distributed here. Historical score reconciliation is partial (ten discrepancies remain). Exact source-version attribution and data usage rights remain unverified; the MIT code license does not extend to third-party data.

The reported experimental results cover 2,690 derived profiles and 5,645 bounded model-score comparisons, not a fully certified integrated product. Exposure-adjusted per-90 metrics are not claimed. The candidate includes experimental fictional M8 clustering, M14 hybrid recommendation and M16 declared tactical fit panels on the gated Scouting V2 route. The M1 launcher keeps this route disabled. Integrated runtime acceptance is pending. M11–M13 are not distributed as trained real-data models.

To run the synthetic demo on Windows x64, install Python 3.13.5 x64, extract the repository ZIP, run `install.bat`, then `start-m1-demo.bat`. Open http://127.0.0.1:8051/similitud if necessary. Third-party data rights are separate from the MIT code license.

## Contacto profesional / Professional contact

**Manuel Adrian Justo Carballal** — Data Analytics & Football Analytics

- **Correo / Email:** [madrianjusto@gmail.com](mailto:madrianjusto@gmail.com)
- **LinkedIn:** [Adrian Justo Carballal](https://www.linkedin.com/in/adrian-justo-carballal/)
- **Portafolio / Portfolio:** [adrianjusto-data.github.io](https://adrianjusto-data.github.io/)
- **Disponibilidad:** abierto a oportunidades profesionales en Data Analytics, Business Intelligence y Football Analytics.
- **Availability:** open to professional opportunities in Data Analytics, Business Intelligence and Football Analytics.

Consulta [LICENSE](LICENSE) para las condiciones aplicables al proyecto. Los datos de terceros conservan sus propias condiciones.

*Proyecto académico y de portafolio. Borrador de presentación previo a la aceptación integrada.*
