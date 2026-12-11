"""Cross-section: visión global de todos los jugadores."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import dash
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import html, dcc, callback, Input, Output

from utils.carga_datos import cargar_final
from utils.similitud import parse_age

dash.register_page(__name__, path='/cross-section', name='Cross-section')

df_all = cargar_final().copy()
df_all['_age'] = df_all['Age'].apply(parse_age) if 'Age' in df_all.columns else np.nan
df_all['_min'] = (pd.to_numeric(df_all['Playing_Time_Min'], errors='coerce')
                  if 'Playing_Time_Min' in df_all.columns else 0)

# ─── Catálogo de métricas (valores reales y percentiles) ─────
# Busca la columna real (sin _pct); si no está, cae al percentil
_METRICAS_RAW = [
    ('Gls90',         'Goles / 90'),
    ('Ast90',         'Asistencias / 90'),
    ('Shots90',       'Tiros / 90'),
    ('SoT90',         'Tiros a puerta / 90'),
    ('Int90',         'Intercepciones / 90'),
    ('TklW90',        'Entradas ganadas / 90'),
    ('Fls90',         'Faltas / 90'),
    ('Fld90',         'Faltas recibidas / 90'),
    ('ShotAccuracy',  'Precisión de tiro'),
    ('GoalEfficiency','Eficiencia goleadora'),
]
_METRICAS_PCT = [
    ('Gls90_pct',         'Percentil: Goles/90'),
    ('Ast90_pct',         'Percentil: Asistencias/90'),
    ('Shots90_pct',       'Percentil: Tiros/90'),
    ('SoT90_pct',         'Percentil: Tiros a puerta/90'),
    ('Int90_pct',         'Percentil: Intercepciones/90'),
    ('TklW90_pct',        'Percentil: Entradas ganadas/90'),
    ('Fls90_pct',         'Percentil: Faltas/90'),
    ('Fld90_pct',         'Percentil: Faltas recibidas/90'),
    ('ShotAccuracy_pct',  'Percentil: Precisión de tiro'),
    ('GoalEfficiency_pct','Percentil: Eficiencia goleadora'),
]

# Filtra solo las métricas que existen en el dataset
def _disponibles(metricas):
    return [(c, l) for c, l in metricas if c in df_all.columns]

METRICAS_RAW_DISP = _disponibles(_METRICAS_RAW)
METRICAS_PCT_DISP = _disponibles(_METRICAS_PCT)

OPCIONES_EJES = []
if METRICAS_RAW_DISP:
    OPCIONES_EJES.append({'label': '📈 Valores reales',
                          'value': '__raw__',
                          'disabled': True})
    OPCIONES_EJES += [{'label': f'   {l}', 'value': c}
                      for c, l in METRICAS_RAW_DISP]
if METRICAS_PCT_DISP:
    OPCIONES_EJES.append({'label': '📊 Percentiles',
                          'value': '__pct__',
                          'disabled': True})
    OPCIONES_EJES += [{'label': f'   {l}', 'value': c}
                      for c, l in METRICAS_PCT_DISP]

# Eje por defecto
DEFAULT_X = METRICAS_RAW_DISP[0][0] if METRICAS_RAW_DISP else (METRICAS_PCT_DISP[0][0] if METRICAS_PCT_DISP else None)
DEFAULT_Y = METRICAS_RAW_DISP[1][0] if len(METRICAS_RAW_DISP) > 1 else DEFAULT_X

# Diccionario de etiquetas bonitas
LABEL = {c: l for c, l in (METRICAS_RAW_DISP + METRICAS_PCT_DISP)}

FAMILIAS = ['DF_Central', 'DF_Lateral', 'MF_Defensivo',
            'MF_Ofensivo', 'FW_Banda', 'FW_Centro']
COLORES_FAMILIA = {
    'DF_Central': '#1E40AF', 'DF_Lateral': '#0891B2',
    'MF_Defensivo': '#059669', 'MF_Ofensivo': '#D97706',
    'FW_Banda': '#DC2626', 'FW_Centro': '#7C2D12',
}


def _empty_fig(msg='Sin datos con esos filtros', h=600):
    fig = go.Figure()
    fig.add_annotation(text=msg, xref='paper', yref='paper',
                       x=0.5, y=0.5, showarrow=False, font=dict(size=16))
    fig.update_layout(height=h, showlegend=False,
                      xaxis={'visible': False}, yaxis={'visible': False})
    return fig


def add_reference_lines(fig, df, x_col, y_col, reference):
    if df.empty:
        return
    for axis,col in [('x',x_col),('y',y_col)]:
        s=df[col]
        if reference=='quartiles':
            refs=[(f'P{int(q*100)}',float(s.quantile(q))) for q in (.25,.5,.75)]
        elif reference=='mean':
            refs=[('Media',float(s.mean()))]
        else:
            refs=[('P50',float(s.median()))]
        grouped={}
        for label,value in refs:
            if np.isfinite(value):
                grouped.setdefault(value,[]).append(label)
        for value,labels in grouped.items():
            kw=dict(line_dash='dash',line_color='#806025',annotation_text='/'.join(labels)+f': {value:.2f}')
            if axis=='x':
                fig.add_vline(x=value,**kw)
            else:
                fig.add_hline(y=value,**kw)

def layout(**_query_parameters):
    return html.Div([
        html.H1('Cross-section', className='ss-title'),
        html.P(f'Visión global de los {len(df_all):,} registros. '
               f'Compara métricas por familia. La dispersión usa jitter visual y hasta 5.000 registros; los valores originales se muestran al pasar el cursor.',
               className='ss-subtitle'),

        html.Div([
            html.Div([html.Label('Familia'),
                      dcc.Dropdown(id='cs-fam', options=FAMILIAS, multi=True,
                                   placeholder='Todas')], className='ss-filter'),
                        html.Div([
                html.Label('Eje X', style={'fontWeight': '600', 'marginBottom': '0.5rem', 'color': 'var(--text-muted)'}),
                dcc.Dropdown(id='cs-x', options=OPCIONES_EJES,
                             value=DEFAULT_X, clearable=False)
            ], style={'flex': '1', 'minWidth': '0'}), # Ocupa la mitad
            
            html.Div([
                html.Label('Eje Y', style={'fontWeight': '600', 'marginBottom': '0.5rem', 'color': 'var(--text-muted)'}),
                dcc.Dropdown(id='cs-y', options=OPCIONES_EJES,
                             value=DEFAULT_Y, clearable=False)
            ], style={'flex': '1', 'minWidth': '0'}), # Ocupa la otra mitad
            html.Div([html.Label('Edad máx.'),
                      dcc.Slider(id='cs-age', min=15, max=40, step=1, value=40,
                                 marks={15: '15', 20: '20', 25: '25',
                                        30: '30', 35: '35', 40: '40'})],
                     className='ss-filter ss-filter-wide'),
            html.Div([html.Label('Minutos mín.'),
                      dcc.Slider(id='cs-min', min=0, max=3000, step=100, value=800,
                                 marks={0: '0', 800: '800', 1500: '1.5k', 3000: '3k'})],
                     className='ss-filter ss-filter-wide'),
        ], className='ss-filters-row'),

        html.Div([html.Label('Referencias estadísticas'), dcc.RadioItems(id='cs-reference', options=[{'label':'Media','value':'mean'},{'label':'Mediana','value':'median'},{'label':'Cuartiles P25/P50/P75','value':'quartiles'}],value='median',inline=True), html.P('Referencias de todos los registros filtrados con ambos valores válidos, antes del jitter y muestreo. Valores altos no siempre son mejores; los empates pueden coincidir con las líneas.')],className='ss-card'),
        html.Div(id='cs-stats', style={'margin': '1rem 0'}),

        html.Div([dcc.Graph(id='cs-scatter', style={'height': '600px'})],
                 className='ss-card'),

        html.Div([
            html.H3('Distribución por familia', style={'marginTop': 0}),
            dcc.Graph(id='cs-box', style={'height': '400px'}),
        ], className='ss-card'),

        html.Div([
            html.H3('Top 10 por métrica Y', style={'marginTop': 0}),
            html.Div(id='cs-top10'),
        ], className='ss-card'),
    ])


@callback(
    Output('cs-scatter', 'figure'),
    Output('cs-stats', 'children'),
    Output('cs-box', 'figure'),
    Output('cs-top10', 'children'),
    Input('cs-fam', 'value'),
    Input('cs-x', 'value'),
    Input('cs-y', 'value'),
    Input('cs-age', 'value'),
    Input('cs-min', 'value'),
    Input('cs-reference','value'),
)
def update(fams, x_col, y_col, age_max, min_min, reference='median'):
    # Guardia contra el KeyError: [None]
    if x_col not in df_all.columns or y_col not in df_all.columns or age_max is None or min_min is None:
        return (_empty_fig('Selecciona métrica en X e Y'),
                html.P('Selecciona métricas', style={'color': '#6B7280'}),
                _empty_fig(h=400),
                html.P('Sin datos', style={'color': '#6B7280'}))

    df = df_all.copy()
    if fams:
        df = df[df['Primary_Position'].isin(fams)]
    df = df[df['_age'].notna() & (df['_age'] <= age_max)]
    df = df[df['_min'] >= min_min]
    for col in {x_col,y_col}:
        df[col] = pd.to_numeric(df[col],errors='coerce')
    df = df.loc[np.isfinite(df[x_col]) & np.isfinite(df[y_col])].copy()

    if len(df) == 0:
        return (_empty_fig(), html.P('0 registros'),
                _empty_fig(h=400), html.P('Sin datos'))

    # ── Jitter para despegar puntos solapados ────────────────
    # Pequeño ruido relativo al rango de cada eje
    rng_x = float(df[x_col].max() - df[x_col].min()) or 1.0
    rng_y = float(df[y_col].max() - df[y_col].min()) or 1.0
    rng = np.random.default_rng(42)
    df = df.copy()
    df['_jx'] = df[x_col] + rng.normal(0, rng_x * 0.008, len(df))
    df['_jy'] = df[y_col] + rng.normal(0, rng_y * 0.008, len(df))

    plot_df = df if len(df) <= 5000 else df.sample(5000, random_state=42)

    es_pct = x_col.endswith('_pct') or y_col.endswith('_pct')
    rango_axis = [0, 100] if es_pct else None

    fig = px.scatter(
        plot_df, x='_jx', y='_jy', color='Primary_Position',
        color_discrete_map=COLORES_FAMILIA,
        hover_data={'Player': True, 'Squad': True, 'TopRole1': True,
                    '_age': True, '_min': True,
                    x_col: ':.2f', y_col: ':.2f',
                    '_jx': False, '_jy': False},
        labels={'_jx': LABEL.get(x_col, x_col),
                '_jy': LABEL.get(y_col, y_col),
                'Primary_Position': 'Familia',
                '_age': 'Edad', '_min': 'Min'},
        opacity=0.82,
    )
    fig.update_traces(marker=dict(size=9, line=dict(width=0.5, color='#ffffff')))
    fig.update_layout(font=dict(size=14), height=600, plot_bgcolor='#F7F9FB',
                      legend=dict(orientation='h', yanchor='bottom', y=1.02),
                      margin=dict(l=40, r=20, t=40, b=40))
    if x_col.endswith('_pct'):
        fig.update_xaxes(range=[0, 100])
    if y_col.endswith('_pct'):
        fig.update_yaxes(range=[0, 100])

    add_reference_lines(fig, df, x_col, y_col, reference)

    # ── Box por familia ─────────────────────────────────────
    fig_box = px.box(
        df, x='Primary_Position', y=y_col,
        color='Primary_Position', color_discrete_map=COLORES_FAMILIA,
        labels={'Primary_Position': 'Familia',
                y_col: LABEL.get(y_col, y_col)},
    )
    fig_box.update_layout(showlegend=False, height=400,
                          plot_bgcolor='#F7F9FB',
                          margin=dict(l=40, r=20, t=20, b=40))

    # ── KPIs ────────────────────────────────────────────────
    stats = html.Div([
        html.Span(f'📊 {len(df):,} registros filtrados',
                  style={'fontWeight': '600'}),
        html.Span(f'  ·  Media {LABEL.get(y_col, y_col)}: '
                  f'{df[y_col].mean():.2f}',
                  style={'color': '#6B7280', 'marginLeft': '1rem'}),
        html.Span(f'  ·  Mediana: {df[y_col].median():.2f}',
                  style={'color': '#6B7280', 'marginLeft': '1rem'}),
        html.Span(f'  ·  Máx: {df[y_col].max():.2f}',
                  style={'color': '#6B7280', 'marginLeft': '1rem'}),
    ])

    # ── Top 10 ──────────────────────────────────────────────
    top = df.nlargest(10, y_col)[['Player', 'Squad', 'Primary_Position',
                                  'TopRole1', y_col, '_age', '_min']]
    rows = []
    for _, r in top.iterrows():
        rows.append(html.Tr([
            html.Td(r['Player'], style={'fontWeight': '600'}),
            html.Td(r.get('Squad', '')),
            html.Td(r.get('Primary_Position', '')),
            html.Td(r.get('TopRole1', '')),
            html.Td(f'{r[y_col]:.2f}', style={'textAlign': 'right',
                                              'color': '#2E86AB',
                                              'fontWeight': '600'}),
            html.Td(f'{int(r["_age"])}' if pd.notna(r['_age']) else '—',
                    style={'textAlign': 'center'}),
            html.Td(f'{int(r["_min"])}' if pd.notna(r['_min']) else '—',
                    style={'textAlign': 'right'}),
        ]))
    top_table = html.Table([
        html.Thead(html.Tr([html.Th(h) for h in
                            ['Jugador', 'Equipo', 'Familia', 'Rol',
                             LABEL.get(y_col, y_col), 'Edad', 'Min']])),
        html.Tbody(rows),
    ], className='ss-table')

    return fig, stats, fig_box, top_table