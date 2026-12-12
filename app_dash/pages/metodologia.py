"""Metodología visible de SmartScout: alcance real y demo sintética."""
import dash
from dash import html, dcc

dash.register_page(__name__, path="/metodologia", name="Metodología")

MD = """
# Metodología y alcance vigente

## Alcance del producto distribuido

SmartScout es una herramienta de apoyo a la exploración de perfiles deportivos, no un sistema de predicción de fichajes. La demostración pública funciona **exclusivamente con perfiles ficticios**. Las cifras de los experimentos históricos corresponden al proyecto de desarrollo privado y no acreditan la validación integral de esta distribución.

El prototipo utiliza similitud coseno, controles de calidad y comparaciones posicionales. Una puntuación de similitud no es una probabilidad de éxito, una estimación de valor de mercado ni una medición causal.

## Fuentes y separación de datos

- **Evaluación histórica privada:** eventos Wyscout de cinco ligas europeas, transformados en un dataset derivado. La atribución de la versión exacta de origen y las condiciones de reutilización **no están verificadas**.
- **Distribución profesional:** código, documentación y capturas ficticias. No contiene los registros históricos ni el dataset derivado.
- **Exclusiones del alcance:** no se incorporan conjuntos de datos de terceros adicionales, ni datos económicos o trayectorias inventadas. La licencia MIT del código no amplía los derechos sobre datos de terceros.
- **Datos de la demo:** fixtures sintéticos que no representan jugadores, clubes ni transacciones reales.

## Procesamiento y calidad de datos del experimento privado

| Etapa | Alcance de la evidencia |
|---|---|
| Ingesta y normalización | 3.071.395 eventos de entrada; 2.832.753 aceptados |
| Control de calidad | 238.642 eventos excluidos (7,77 %); 226.039 sin asignación a perfiles |
| Dataset derivado | 2.690 perfiles históricos; exclusivamente en evaluación privada |
| Preparación | Cohortes posicionales, normalización basada en entrenamiento y métricas con denominadores válidos |
| Comparación experimental | M2, M3 y M4; 5.645 comparaciones acotadas entre modelo y puntuación |

La actividad OD003 puede expresarse por **100 eventos aceptados**, pero no como productividad por 90 minutos: los minutos de exposición no están verificados. Persisten diez discrepancias de marcador, y las convenciones de autogoles y asistencias son provisionales. La aceptación de OD003 es descriptiva y privada, no una autorización de publicación.

## Modelos y disponibilidad

| Modelo | Estado y límites |
|---|---|
| M1 | Baseline histórico congelado; launcher independiente con fixture sintético |
| M2 | Similitud coseno con normalización global; demostración interactiva y evaluación histórica |
| M3 | Comparación posicional con ponderación exploratoria por redundancia; demostración interactiva |
| M4 | Ponderación configurable por familias posicionales; demostración interactiva |
| M8 | Clustering exploratorio con 13 dimensiones: **solo demostración ficticia** en Scouting V2 |
| M14 | Ranking multicriterio con pesos declarados: **solo demostración ficticia** en Scouting V2 |
| M16 | Encaje descriptivo con intervalos y tolerancias declaradas: **solo demostración ficticia** en Scouting V2 |
| M11–M13 | Investigación sin despliegue predictivo, económico ni de equivalencia real entre ligas |

En M14 y M16 los criterios activos ausentes generan exclusiones explícitas; no se imputan resultados. Las etiquetas de M8 son arbitrarias, y no existe evidencia de estabilidad o capacidad predictiva con jugadores reales. La funcionalidad experimental requiere habilitar conscientemente la demo sintética; no existe activación con datos reales.

## Evaluación y reproducibilidad

En el desarrollo existen **240 métodos de prueba canónicos aceptados**, incluidos 39 incrementales sintéticos o de componentes. No equivalen a 240 pruebas de aceptación del producto integrado. La comparación experimental utiliza entrenamiento en Italia, Francia y Alemania y holdout en Inglaterra y España. El solapamiento Top 10 indica sensibilidad de rankings, no precisión de scouting.

La demo M1 se abre con el launcher independiente; Scouting V2 incluye el laboratorio interactivo M2–M4 sobre perfiles ficticios, ejecutando el mismo motor del estudio. Ambos funcionan localmente. La validación de dependencias y HTTP no demuestra por sí sola el funcionamiento completo de todas las interacciones en un navegador.

## Limitaciones y conclusiones

El prototipo sirve para **explorar comparaciones estadísticas auditables**, formular hipótesis y explicar decisiones de filtrado. No demuestra detección de talento infravalorado, rendimiento futuro, valoración económica ni éxito de fichaje. No deben incorporarse fuentes no autorizadas ni extrapolar resultados ficticios a futbolistas reales.

Consulta la documentación del repositorio para las condiciones de instalación, la atribución pendiente, las restricciones de uso y el alcance técnico de la evaluación.
"""


def layout(**_query_parameters):
    return html.Div([
        html.H1("Metodología", className="ss-title"),
        html.P("Alcance actual, trazabilidad y límites de la aplicación distribuida.",
               className="ss-subtitle"),
        html.Div([
            html.Div([html.Div(value, className="value"),
                      html.Div(label, className="label")], className="ss-kpi")
            for label, value in [
                ("Perfiles históricos privados", "2.690"),
                ("Pruebas canónicas aceptadas", "240"),
                ("Datos reales en la demo", "0"),
            ]
        ], className="ss-kpi-grid"),
        html.P("La demo usa perfiles ficticios; no se redistribuye el dataset histórico. "
               "Los resultados experimentales no certifican el producto integrado.",
               className="ss-disclosure"),
        html.Div([
            html.Div([html.Strong(name), html.P(detail)], className="ss-card")
            for name, detail in [
                ("Datos", "Origen histórico, controles y restricciones de derechos"),
                ("Comparación", "M1–M4 y sensibilidad estadística"),
                ("Extensión", "M8, M14 y M16 exclusivamente ficticios"),
                ("Limitaciones", "Sin inferencias de valor ni predicciones reales"),
            ]
        ], className="ss-module-grid"),
        html.Div(dcc.Markdown(MD, className="dash-markdown"),
                 className="ss-card", style={"padding": "2rem"}),
    ])
