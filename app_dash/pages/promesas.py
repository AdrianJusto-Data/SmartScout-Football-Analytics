"""Top promesas y recomendaciones generadas por el CLI de Fase 07."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils.presentation_labels import column_label
import dash
from urllib.parse import urlencode
import pandas as pd
from dash import html, dcc, callback, Input, Output
from dash import dash_table
from dash.dash_table.Format import Format, Scheme

from utils.carga_datos import (
    cargar_top_promesas, cargar_recomendaciones,
    listar_recomendaciones, league_emoji,
)

dash.register_page(__name__, path='/promesas', name='Top promesas')

COLS = ['Player', 'Age', 'Squad', 'Liga_Nombre', 'Temporada',
        'Primary_Position', 'TopRole1', 'TopRole1_Score',
        'Similitud_pct', 'Final_Score']

NUM_COLS_1DEC = {'Age', 'TopRole1_Score', 'Similitud_pct', 'Final_Score'}


def _normalizar_esquema(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if 'Age' not in df.columns and 'Age_ref' in df.columns:
        df['Age'] = df['Age_ref']
    df['Age'] = pd.to_numeric(df.get('Age'), errors='coerce')
    if 'Playing_Time_Min' not in df.columns and 'Minutos' in df.columns:
        df['Playing_Time_Min'] = df['Minutos']
    if 'Playing_Time_Min' in df.columns:
        df['Playing_Time_Min'] = pd.to_numeric(df['Playing_Time_Min'],
                                                errors='coerce')
    else:
        df['Playing_Time_Min'] = 0.0
    if 'Final_Score' not in df.columns:
        df['Final_Score'] = df.get('Similitud_pct', 0.0)
    if 'TopRole1_Score' not in df.columns:
        df['TopRole1_Score'] = pd.NA
    return df


def _build_columns(cols):
    out = []
    for c in cols:
        cfg = {'name': column_label(c), 'id': c}
        if c in NUM_COLS_1DEC:
            cfg.update({'type': 'numeric',
                        'format': Format(precision=1, scheme=Scheme.fixed)})
        out.append(cfg)
    return out


def layout(**_query_parameters):
    recomendaciones = listar_recomendaciones()
    opciones = [{'label': '📋 Top promesas (Fase 05)', 'value': '__top__'}]
    opciones += [{'label': f'🎯 {r}', 'value': r} for r in recomendaciones]

    return html.Div([
        html.H1('Top promesas', className='ss-title'),
        html.P('Ranking por Final Score y recomendaciones del CLI de Fase 07. Si la fuente no contiene Final Score, el ranking usa similitud como sustituto; no equivale a rendimiento ni predicción.',
               className='ss-subtitle'),
        dcc.Dropdown(id='prom-source', options=opciones,
                     value='__top__', style={'marginBottom': '1rem'}),
        html.Div([
            html.Div([
                html.Label('Edad máx.'),
                dcc.Slider(id='prom-age', min=15, max=40, step=1, value=23,
                           marks={15: '15', 20: '20', 23: '23',
                                  30: '30', 40: '40'}),
            ], className='ss-filter ss-filter-wide'),
            html.Div([
                html.Label('Minutos mín.'),
                dcc.Slider(id='prom-min', min=0, max=3000, step=100, value=800,
                           marks={0: '0', 800: '800', 1500: '1.5k', 3000: '3k'}),
            ], className='ss-filter ss-filter-wide'),
            html.Div([
                html.Label('Familia'),
                dcc.Dropdown(id='prom-fam',
                             options=['DF_Central', 'DF_Lateral',
                                      'MF_Defensivo', 'MF_Ofensivo',
                                      'FW_Banda', 'FW_Centro'],
                             multi=True, placeholder='Todas'),
            ], className='ss-filter'),
        ], className='ss-filters-row'),
        dcc.Loading(html.Div(id='prom-content')),
    ])


@callback(
    Output('prom-content', 'children'),
    Input('prom-source', 'value'),
    Input('prom-age', 'value'),
    Input('prom-min', 'value'),
    Input('prom-fam', 'value'),
)
def render(source, age_max, min_min, fams):
    if source == '__top__':
        df = cargar_top_promesas()
        titulo = 'Top promesas (Fase 05)'
    else:
        df = cargar_recomendaciones(source)
        titulo = source

    if df.empty:
        return html.P(f'No hay datos para {source}.',
                      style={'color': '#6B7280'})

    df = _normalizar_esquema(df)

    if age_max is not None:
        df = df[df['Age'].notna() & (df['Age'] <= age_max)]
    if min_min:
        df = df[df['Playing_Time_Min'] >= min_min]
    if fams:
        df = df[df['Primary_Position'].isin(fams)]

    df['Final_Score'] = pd.to_numeric(df['Final_Score'], errors='coerce')
    df = df.sort_values('Final_Score', ascending=False,
                        na_position='last').head(100)

    cols = [c for c in COLS if c in df.columns]
    for c in NUM_COLS_1DEC:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors='coerce').round(1)

    data = df[cols].fillna('').to_dict('records')
    if 'Liga_Nombre' in cols:
        for row in data:
            if isinstance(row.get('Liga_Nombre'), str) and row['Liga_Nombre']:
                row['Liga_Nombre'] = league_emoji(row['Liga_Nombre'])

    return html.Div([
        html.P([html.B(titulo), f'  ·  {len(df)} registros'],
               style={'margin': '1rem 0 0.5rem'}),
        html.Div([html.Div([html.H3(str(row.get('Player','—'))), html.P(str(row.get('TopRole1','—')).replace('_',' ')), html.Strong(f"Puntuación de ranking: {row['Final_Score']}"), dcc.Link('Consultar ficha', href='/ficha?'+urlencode({'player':str(row.get('Player',''))}), className='ss-module-link')], className='ss-card') for _,row in df.dropna(subset=['Final_Score']).head(3).iterrows()], className='ss-module-grid'),
        dash_table.DataTable(
            columns=_build_columns(cols),
            data=data,
            sort_action='native',
            page_size=25,
            style_cell={'textAlign': 'left', 'padding': '8px 12px',
                        'fontSize': '0.85rem'},
            style_header={'backgroundColor': '#2E86AB', 'color': 'white',
                          'fontWeight': '600'},
            style_data_conditional=[
                {'if': {'row_index': 'odd'}, 'backgroundColor': '#F7F9FB'},
            ],
        ),
    ])