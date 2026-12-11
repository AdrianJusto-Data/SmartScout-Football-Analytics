"""Similitud: interfaz del KNN (player y role)."""
from utils.real_presentation import independent_mode
if independent_mode():
    import dash
    from utils.real_presentation import page_layout, register_callbacks
    dash.register_page(__name__, path="/similitud", name="Similitud")
    import os
    EXPANSION = os.environ.get("SMARTSCOUT_EXPANSION_PREVIEW") == "1"
    if EXPANSION:
        from dash import html
        from utils import expansion_ui
        expansion_ui.register_callbacks()
    def layout(**query):
        original = page_layout("similarity", **query)
        return html.Div([original, expansion_ui.layout()]) if EXPANSION else original
    register_callbacks("similarity")
else:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

    from types import SimpleNamespace
    from utils.presentation_labels import column_label
    import dash
    import plotly.graph_objects as go
    from urllib.parse import urlencode
    import numpy as np
    import pandas as pd
    from dash import html, dcc, callback, Input, Output
    from dash import dash_table

    from utils.carga_datos import (
        cargar_final_preparado, league_emoji, normalize_similarity,
    )
    from utils.similitud import (
        FEATURES, FAMILIAS_VALIDAS, ROLES_CONFIG,
        vector_de_jugador, vector_de_rol,
        aplicar_filtros, buscar_similares, normalizar_nombre,
    )

    dash.register_page(__name__, path='/similitud', name='Similitud')

    df = cargar_final_preparado()
    PLAYERS = sorted(df['Player'].dropna().unique())
    ROLES = sorted(ROLES_CONFIG.keys())

    COLS_TABLA = ['Player', 'Age', 'Squad', 'Liga_Nombre', 'Temporada',
                  'Primary_Position', 'TopRole1', 'Similitud_norm', 'Similitud_pct']


    def _filtros_ui(prefix):
        return html.Div([
            html.Div([
                html.Label('Familia'),
                dcc.Dropdown(id=f'{prefix}-fam', options=FAMILIAS_VALIDAS,
                             multi=True, placeholder='Todas'),
            ], className='ss-filter'),
            html.Div([
                html.Label('Edad máx.'),
                dcc.Slider(id=f'{prefix}-age', min=15, max=40, step=1, value=23,
                           marks={15: '15', 20: '20', 25: '25', 30: '30', 35: '35', 40: '40'}),
            ], className='ss-filter ss-filter-wide'),
            html.Div([
                html.Label('Minutos mín.'),
                dcc.Slider(id=f'{prefix}-min', min=0, max=3000, step=100, value=800,
                           marks={0: '0', 800: '800', 1500: '1.5k', 3000: '3k'}),
            ], className='ss-filter ss-filter-wide'),
            html.Div([
                html.Label('Top N'),
                dcc.Slider(id=f'{prefix}-top', min=5, max=50, step=5, value=15,
                           marks={5: '5', 15: '15', 30: '30', 50: '50'}),
            ], className='ss-filter ss-filter-wide'),
        ], className='ss-filters-row')


    def layout(**_query_parameters):
        return html.Div([
            html.H1('Similitud de jugadores', className='ss-title'),
            html.P('Encuentra jugadores parecidos a un jugador o a un rol.',
                   className='ss-subtitle'),

            dcc.Tabs([
                dcc.Tab(label='Por jugador', children=[
                    html.Div([
                        dcc.Dropdown(
                            id='sim-player',
                            value=_query_parameters.get('player') if isinstance(_query_parameters.get('player'), str) and _query_parameters.get('player') in PLAYERS else None,
                            options=[{'label': p, 'value': p} for p in PLAYERS],
                            placeholder='Jugador de referencia...',
                            searchable=True,
                        ),
                        html.Div([
                            html.Label('Estrategia de referencia'),
                            dcc.RadioItems(
                                id='sim-strategy',
                                options=[
                                    {'label': ' Temporada con más minutos',
                                     'value': 'max-minutes'},
                                    {'label': ' Media ponderada 3 temporadas',
                                     'value': 'weighted-avg-3'},
                                ],
                                value='weighted-avg-3',
                                labelStyle={'display': 'inline-block',
                                            'marginRight': '1rem'},
                            ),
                        ], style={'marginTop': '1rem'}),
                        _filtros_ui('sim-p'),
                        dcc.Loading(html.Div(id='sim-p-result')),
                    ]),
                ]),
                dcc.Tab(label='Por rol', children=[
                    html.Div([
                        dcc.Dropdown(
                            id='sim-role',
                            options=[{'label': r, 'value': r} for r in ROLES],
                            placeholder='Rol de referencia...',
                        ),
                        _filtros_ui('sim-r'),
                        dcc.Loading(html.Div(id='sim-r-result')),
                    ]),
                ]),
            ]),
        ])


    def _tabla_resultados(res, ref_label):
        if res.empty:
            return html.P('Sin resultados.', style={'color': '#6B7280'})

        res = res.copy()
        sims_norm = normalize_similarity(res['Similitud_pct'].tolist())
        res['Similitud_norm'] = sims_norm
        res['Liga_Nombre'] = res['Liga_Nombre'].apply(league_emoji)

        cols = [c for c in COLS_TABLA if c in res.columns]
        data = res[cols].fillna('').to_dict('records')

        top = res.head(8).iloc[::-1]
        fig = go.Figure(go.Bar(x=top['Similitud_pct'], y=top['Player'], orientation='h', marker_color='#193b60', text=top['Similitud_pct'].map(lambda x: f'{x:.2f}%'), textposition='auto'))
        fig.update_layout(title='Similitud coseno · primeros candidatos', xaxis=dict(range=[0,100], title='Coseno (%)'), height=360, template='plotly_white', margin=dict(l=20,r=25,t=55,b=45))
        return html.Div([
            html.P([
                html.B(f'Referencia: {ref_label}'),
                f'  ·  {len(res)} candidatos devueltos',
            ], style={'margin': '1rem 0 0.5rem'}),
            dcc.Graph(figure=fig, config={'displayModeBar':False}),
            html.Div([dcc.Link('Ver ficha: '+str(p), href='/ficha?'+urlencode({'player':p}), className='ss-module-link') for p in res['Player'].head(3)]),
            dash_table.DataTable(
                columns=[{'name': column_label(c), 'id': c} for c in cols],
                data=data,
                sort_action='native',
                page_size=15,
                style_cell={'textAlign': 'left', 'padding': '8px 12px',
                            'fontSize': '0.85rem'},
                style_header={'backgroundColor': '#2E86AB', 'color': 'white',
                              'fontWeight': '600'},
                style_data_conditional=[
                    {'if': {'row_index': 'odd'}, 'backgroundColor': '#F7F9FB'},
                    {'if': {'filter_query': '{Similitud_norm} = 100',
                            'column_id': 'Similitud_norm'},
                     'backgroundColor': '#D1FAE5', 'fontWeight': 'bold'},
                ],
            ),
            html.P('ℹ️ El índice relativo se calcula dentro del conjunto devuelto '
                   '(top=100%, último=0%; si todos coinciden, 50%). "Similitud_pct" es la similitud de coseno bruta.',
                   style={'color': '#6B7280', 'fontSize': '0.8rem',
                          'marginTop': '0.5rem'}),
        ])


    def _build_args(mode, age_max, min_min, family, min_pct=None, max_pct=None):
        return SimpleNamespace(
            mode=mode, age=None, age_min=None, age_max=age_max,
            altura=None, altura_min=None, altura_max=None,
            min_minutes=min_min, liga=None, season=None, valor_max=None,
            min_pct=min_pct or [], max_pct=max_pct or [],
            family=family or None, same_family=False,
        )


    @callback(
        Output('sim-p-result', 'children'),
        Input('sim-player', 'value'),
        Input('sim-strategy', 'value'),
        Input('sim-p-fam', 'value'),
        Input('sim-p-age', 'value'),
        Input('sim-p-min', 'value'),
        Input('sim-p-top', 'value'),
    )
    def buscar_por_jugador(player, strategy, family, age_max, min_min, top):
        if not player:
            return html.P('Selecciona un jugador de referencia.',
                          style={'color': '#6B7280'})
        try:
            from utils.presentation_identity import safe_reference
            if not safe_reference(df, player):
                raise ValueError('Referencia ausente o ambigua')
            vec, info = vector_de_jugador(df, player, strategy)
            args = _build_args('player', age_max, min_min, family)
            df_fil, _ = aplicar_filtros(df, args, info)
            if df_fil.empty:
                return html.P('Sin candidatos tras filtros.',
                              style={'color': '#EF4444'})
            res = buscar_similares(df_fil, vec, top, excluir_norm=normalizar_nombre(info['Player']))
            return _tabla_resultados(res, f"{info['Player']} ({info['TopRole1']})")
        except Exception:
            return html.P('No se pudo completar la búsqueda. Revisa la referencia y los filtros.', style={'color': '#EF4444'})


    @callback(
        Output('sim-r-result', 'children'),
        Input('sim-role', 'value'),
        Input('sim-r-fam', 'value'),
        Input('sim-r-age', 'value'),
        Input('sim-r-min', 'value'),
        Input('sim-r-top', 'value'),
    )
    def buscar_por_rol(role, family, age_max, min_min, top):
        if not role:
            return html.P('Selecciona un rol de referencia.',
                          style={'color': '#6B7280'})
        import os
        if os.environ.get('SMARTSCOUT_SYNTHETIC_DEMO') == '1':
            return html.P('Centroides de referencia no disponibles en la demo sintética. Usa la búsqueda por jugador.')
        try:
            vec, info = vector_de_rol(df, role)
            args = _build_args('role', age_max, min_min, family)
            df_fil, _ = aplicar_filtros(df, args, info)
            if df_fil.empty:
                return html.P('Sin candidatos tras filtros.',
                              style={'color': '#EF4444'})
            res = buscar_similares(df_fil, vec, top)
            return _tabla_resultados(res, f"{info['Rol']} ({info['Familia']})")
        except Exception as e:
            return html.P('No se pudo calcular el centroide de referencia.', style={'color': '#EF4444'})

        # ─── Rating por posición (0-100) ───────────────────────────────
    PESOS_RATING = {
        'DF_Central': {
            'Int90_pct': 0.25, 'TklW90_pct': 0.20,
            'inv:Fls90_pct': 0.10, 'inv:CrdY90_pct': 0.10,
            'inv:CrdR90_pct': 0.05,
            'Ast90_pct': 0.05, 'Gls90_pct': 0.05,
            'Shots90_pct': 0.05, 'SoT90_pct': 0.05,
            'ShotAccuracy_pct': 0.05, 'GoalEfficiency_pct': 0.05,
        },
        'DF_Lateral': {
            'Int90_pct': 0.15, 'TklW90_pct': 0.15,
            'Ast90_pct': 0.20, 'Gls90_pct': 0.05,
            'inv:Fls90_pct': 0.10, 'inv:CrdY90_pct': 0.05,
            'inv:CrdR90_pct': 0.05, 'Fld90_pct': 0.05,
            'Shots90_pct': 0.05, 'SoT90_pct': 0.05,
            'ShotAccuracy_pct': 0.05, 'GoalEfficiency_pct': 0.05,
        },
        'MF_Defensivo': {
            'Int90_pct': 0.20, 'TklW90_pct': 0.20,
            'Ast90_pct': 0.15, 'inv:Fls90_pct': 0.10,
            'inv:CrdY90_pct': 0.05, 'inv:CrdR90_pct': 0.05,
            'Gls90_pct': 0.05, 'Shots90_pct': 0.05,
            'SoT90_pct': 0.05, 'ShotAccuracy_pct': 0.05,
            'GoalEfficiency_pct': 0.05,
        },
        'MF_Ofensivo': {
            'Gls90_pct': 0.20, 'Ast90_pct': 0.20,
            'Shots90_pct': 0.10, 'SoT90_pct': 0.10,
            'ShotAccuracy_pct': 0.10, 'GoalEfficiency_pct': 0.10,
            'Int90_pct': 0.05, 'TklW90_pct': 0.05,
            'inv:Fls90_pct': 0.05, 'inv:CrdY90_pct': 0.05,
        },
        'FW_Banda': {
            'Gls90_pct': 0.25, 'Ast90_pct': 0.20,
            'Shots90_pct': 0.15, 'SoT90_pct': 0.15,
            'ShotAccuracy_pct': 0.10, 'GoalEfficiency_pct': 0.10,
            'Fld90_pct': 0.05,
        },
        'FW_Centro': {
            'Gls90_pct': 0.35, 'Ast90_pct': 0.10,
            'Shots90_pct': 0.15, 'SoT90_pct': 0.10,
            'ShotAccuracy_pct': 0.15, 'GoalEfficiency_pct': 0.15,
        },
    }


    def calcular_position_rating(df: pd.DataFrame) -> pd.Series:
        """Rating 0-100 por familia, ponderando las features de su zona.

        - Usa las 12 features activas (SCA90/GCA90 fuera por gap).
        - Invierte Fls90, CrdY90, CrdR90 (menos es mejor).
        - Pondera según importancia por familia (un central pesa más por
          defensa, un delantero por ataque).
        - Ignora features ausentes o NaN (normaliza por la suma de pesos
          efectivamente usados).
        """
        def _calc(row):
            fam = row.get('Primary_Position', '')
            pesos = PESOS_RATING.get(fam)
            if not pesos:
                return np.nan
            total = 0.0
            peso_sum = 0.0
            for key, w in pesos.items():
                inv = key.startswith('inv:')
                col = key[4:] if inv else key
                if col not in row or pd.isna(row[col]):
                    continue
                val = float(row[col])
                if inv:
                    val = 100.0 - val
                total += val * w
                peso_sum += w
            if peso_sum == 0:
                return np.nan
            return round(total / peso_sum, 1)

        return df.apply(_calc, axis=1)
