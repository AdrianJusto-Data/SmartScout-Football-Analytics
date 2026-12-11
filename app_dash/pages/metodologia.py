"""Metodología del TFM."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import dash
from dash import html, dcc

dash.register_page(__name__, path='/metodologia', name='Metodología')

MD = """
# Metodología

## Alcance de la demostración

Los resultados son descriptivos o heurísticos salvo evidencia específica de validación predictiva. La similitud no es probabilidad de éxito; las valoraciones no son precios de transferencia. Las cifras históricas de validación se reproducen como resultados reportados, no como una nueva auditoría independiente. Existe solapamiento entre jugadores de referencia y casos de evaluación histórica; por tanto, estas cifras no constituyen una evaluación independiente fuera de muestra y pueden sobreestimar la generalización.

## Arquitectura del pipeline

| Fase | Responsabilidad | Salida principal |
|---|---|---|
| **01 — Extracción** | Scraping de FBref vía ScraperFC (13 ligas × 3 temporadas) | `data/bronze/scouting_dataset_RAW` |
| **02 — Preparación** | Limpieza, métricas por 90', percentiles por familia, Factor de Liga | `data/silver/scouting_dataset_PREPARADO` |
| **03 — Enriquecimiento** | Posición y familia vía Transfermarkt + correcciones manuales | `data/silver/scouting_dataset_ENRIQUECIDO` |
| **04 — Motor de roles** | Similitud de coseno contra 17 roles (3 modelos c/u) | `data/silver/scouting_dataset_CON_ROLES` |
| **05 — Puntuación** | `Final_Score` = 50 % Calidad + 30 % Potencial + 20 % Confianza | `data/gold/scouting_dataset_FINAL`, `top_promesas.csv` |
| **06a — K-Means** | Análisis exploratorio no supervisado (K=20) | `reports/informe_kmeans.csv`, figuras |
| **06b — Validación cruzada** | Auditoría por jugador con ground truth (51 casos, temporada específica) | `reports/validacion_cruzada_por_jugador.csv` |
| **07 — Similitud KNN** | CLI operativa de scouting (jugador↔jugador, rol↔jugador) | `reports/similitud_*`, `recomendaciones_*` |
| **08 — App Dash** | Interfaz visual (9 páginas: Inicio, Explorador, Ficha, Comparador, Similitud, Cross-section, Top promesas, Recomendaciones, Metodología) | `app_dash/` |

## Validación (Fase 06b, temporada específica)

Sobre los **51 casos** del ground truth:

| Métrica | Valor |
|---|---|
| **Familia correcta** | **49/51 (96.1 %)** |
| **Top-1 directo** | **36/51 (70.6 %)** |
| **Top-1 tolerante** | **39/51 (76.5 %)** |
| **Top-3** | **49/51 (96.1 %)** |

**Lectura clave:** los 2 fallos de Top-3 **son exactamente los 2 fallos de familia**. Cuando Fase 03 acierta la familia, Top-3 es 100 % (49/49). Este resultado describe únicamente los 51 casos reportados; no demuestra ausencia de errores del motor ni generalización a otros jugadores.

| Categoría | n | Familia correcta | Top-1 directo | Top-1 tolerante | Top-3 |
|---|---|---|---|---|---|
| Central | 9 | 8 | 6 | 6 | 8 |
| Creativo | 9 | 8 | 6 | 6 | 8 |
| Delantero | 9 | 9 | 7 | 8 | 9 |
| Extremo | 9 | 9 | 6 | 7 | 9 |
| Lateral | 9 | 9 | 6 | 7 | 9 |
| Pivote | 6 | 6 | 5 | 5 | 6 |

## Rating por posición (`Position_Rating`)

`Position_Rating` es una nota **0–100** que mide el rendimiento de un jugador **dentro de su familia**, para poder comparar jugadores del mismo perfil con criterio único.

**Cómo se calcula:** media ponderada de los percentiles de las 12 features activas, con pesos definidos por familia en `utils/similitud.py` (`PESOS_RATING`).

- **`DF_Central`**: 25 % `Int90`, 20 % `TklW90`, 10 % `inv:Fls90`, 10 % `inv:CrdY90`, 5 % `inv:CrdR90`, y el resto repartido entre `Ast90`, `Gls90`, `Shots90`, `SoT90`, `ShotAccuracy`, `GoalEfficiency`.
- **`MF_Defensivo`**: 20 % `Int90`, 20 % `TklW90`, 15 % `Ast90`, 10 % `inv:Fls90`, y el resto en ataque.
- **`MF_Ofensivo`**: 20 % `Gls90`, 20 % `Ast90`, 10 % cada uno de `Shots90`, `SoT90`, `ShotAccuracy`, `GoalEfficiency`, y 5 % cada uno de defensa.
- **`FW_Banda`**: 25 % `Gls90`, 20 % `Ast90`, 15 % `Shots90`, 15 % `SoT90`, 10 % `ShotAccuracy`, 10 % `GoalEfficiency`, 5 % `Fld90`.
- **`FW_Centro`**: 35 % `Gls90`, 15 % `Shots90`, 15 % `ShotAccuracy`, 15 % `GoalEfficiency`, 10 % `SoT90`, 10 % `Ast90`.

**Inversión de features:** `Fls90`, `CrdY90` y `CrdR90` se invierten (`100 − pct`) porque **menos es mejor** (menos faltas, menos tarjetas). El resto se usa directamente (más es mejor).

**`Position_Rank`** es el ranking de `Position_Rating` dentro de cada familia (`1` = mejor central, `2` = segundo, etc.). Se muestra resaltado en el Explorador.

## Gap SCA90 / GCA90

Las columnas `goal and shot creation_*` del RAW están **vacías** (ScraperFC no devolvió datos para estas ligas/temporadas). El pipeline las imputa a 0 y la similitud se calcula sobre **12 features activas** (no 14).

**Consecuencia:** los roles creativos (`Interior_Creativo`, `Mediapunta`, `Extremo_Invertido`) están peor discriminados porque `SCA90_pct` y `GCA90_pct` son sus principales señales.

**Decisión metodológica:** documentar el gap, no re-scrapear. Se probó el fix de `PREFIJOS_TABLAS` y el problema es de disponibilidad de datos, no de código.

## Limitaciones conocidas

1. **Familias ruidosas en ligas menores.** Algunos jugadores aparecen con familia `MF_Defensivo` aunque su perfil real es más ofensivo. Es ruido de Transfermarkt, no del motor.
2. **Similitud ordinal.** Los valores absolutos (97–99 %) no son interpretables como "es un 99 % Rodri". Son comparables **dentro del mismo conjunto de candidatos**. En la app se ofrece `Similitud_norm` (relativa: top = 100 %, último = 0 %) para evitar esta trampa.
3. **Deduplicación.** Un jugador puede aparecer varias veces (una por temporada). El CLI los mantiene todos; la app deduplica por `Player` al mostrar similares.
4. **Sesgo del ground truth.** Los 51 casos son jugadores de las 5 grandes ligas. El 96.1 % de Top-3 es honesto, pero puede sobreestimar el rendimiento en ligas menores.
5. **Sin valor de mercado.** El filtro `--valor-max` solo está activo si el dataset contiene `valor_mercado_eur`. Actualmente no está integrado en el Parquet final.

## Decisiones de diseño

- **Streamlit descartado** por falta de control sobre layout y estado. Se usa **Plotly Dash** (open source, gratuita, personalización total).
- **Refactor de Fase 07**: la lógica pura vive en `app_dash/utils/similitud.py`, reutilizada por el CLI y por la app. Sin duplicación.
- **Percentiles crudos + coseno** en lugar de `StandardScaler` + euclidiana: coherencia total con Fase 04.
- **`weighted-avg-3`** solo en Fase 07 (no en Fase 05): la similitud busca perfil consolidado, el score busca estado actual.
"""


def layout(**_query_parameters):
    return html.Div([
        html.H1('Metodología', className='ss-title'),
        html.P('Documentación técnica del proyecto SmartScout.',
               className='ss-subtitle'),
        html.Div([html.Div([html.Div(v, className='value'), html.Div(k, className='label')], className='ss-kpi') for k,v in [('Familia correcta','49/51'),('Top-1 directo','36/51'),('Top-3','49/51')]], className='ss-kpi-grid'),
        html.P('Validación histórica reportada: 51 casos, no los 51 perfiles ficticios de la demo.', className='ss-disclosure'),
        html.Div([html.Div([html.Strong(n), html.P(d)], className='ss-card') for n,d in [('01–03 · Datos','Extracción, preparación y enriquecimiento'),('04–05 · Perfilado','Roles y puntuación'),('06 · Validación','Contraste histórico y clustering'),('07–08 · Aplicación','KNN y Dash')]], className='ss-module-grid'),
        # Usamos la clase ss-card y el texto de Markdown
        html.Div(
            dcc.Markdown(MD, className='dash-markdown'), 
            className='ss-card', 
            style={'padding': '2rem'}
        ),
    ])