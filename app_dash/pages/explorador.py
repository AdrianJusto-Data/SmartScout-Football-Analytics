"""Explorador: tabla filtrable de los 21k jugadores."""
from utils.real_presentation import independent_mode
if independent_mode():
    import dash
    from utils.real_presentation import page_layout, register_callbacks
    dash.register_page(__name__, path="/explorador", name="Explorador")
    def layout(**query):
        return page_layout("explorer", **query)
    register_callbacks("explorer")
else:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

    from utils.presentation_labels import column_label
    import dash
    import pandas as pd
    from dash import html, dcc, callback, Input, Output
    from dash import dash_table
    from dash.dash_table.Format import Format, Scheme

    from utils.carga_datos import cargar_final, league_emoji
    from utils.similitud import parse_age, calcular_position_rating  # NUEVO

    dash.register_page(__name__, path='/explorador', name='Explorador')

    df_all = cargar_final().copy()
    df_all['Position_Rating'] = calcular_position_rating(df_all)  # NUEVO
    df_all['Position_Rank'] = (  # NUEVO: ranking dentro de la familia
        df_all.groupby('Primary_Position')['Position_Rating']
              .rank(ascending=False, method='min')
    )

    LIGAS = sorted(df_all['Liga_Nombre'].dropna().unique()) if 'Liga_Nombre' in df_all.columns else []
    TEMPORADAS = sorted(df_all['Temporada'].dropna().astype(str).unique(), reverse=True) if 'Temporada' in df_all.columns else []
    FAMILIAS = sorted(df_all['Primary_Position'].dropna().unique()) if 'Primary_Position' in df_all.columns else []

    COLS_VISIBLES = [
        'Player', 'Age', 'Squad', 'Liga_Nombre', 'Temporada',
        'Primary_Position', 'TopRole1',
        'Position_Rating', 'Position_Rank',  # NUEVO
        'TopRole1_Score', 'Final_Score',
        'Gls90_pct', 'Ast90_pct', 'Int90_pct', 'TklW90_pct',
    ]

    PCT_COLS = ['Gls90_pct', 'Ast90_pct', 'Int90_pct', 'TklW90_pct']
    SCORE_COLS = ['TopRole1_Score', 'Final_Score', 'Position_Rating']  # NUEVO


    def build_columns():
        cols = []
        for c in COLS_VISIBLES:
            cfg = {'name': column_label(c), 'id': c}
            if c == 'Age' or c == 'Position_Rank':
                cfg.update({'type': 'numeric',
                            'format': Format(precision=0, scheme=Scheme.fixed)})
            elif c in PCT_COLS or c in SCORE_COLS:
                cfg.update({'type': 'numeric',
                            'format': Format(precision=1, scheme=Scheme.fixed)})
            cols.append(cfg)
        return cols


    def build_style_rules(dark=False):
        rules = []
        # ⚠️ Filas impares PRIMERO para que no sobrescriba los colores
        rules.append({'if': {'row_index': 'odd'}, 'backgroundColor': 'var(--bg-main)'})

        for col in PCT_COLS:
            rules.append({'if': {'filter_query': f'{{{col}}} >= 90', 'column_id': col},
                          'backgroundColor': '#10B981', 'color': 'white',
                          'fontWeight': '600'})
            rules.append({'if': {'filter_query': f'{{{col}}} >= 80 && {{{col}}} < 90',
                                 'column_id': col},
                          'backgroundColor': '#34D399', 'color': '#064E3B'})
            rules.append({'if': {'filter_query': f'{{{col}}} >= 70 && {{{col}}} < 80',
                                 'column_id': col},
                          'backgroundColor': '#A7F3D0', 'color': '#064E3B'})
            rules.append({'if': {'filter_query': f'{{{col}}} >= 50 && {{{col}}} < 70',
                                 'column_id': col},
                          'backgroundColor': '#FEF3C7', 'color': '#78350F'})
            rules.append({'if': {'filter_query': f'{{{col}}} < 30', 'column_id': col},
                          'backgroundColor': '#FEE2E2', 'color': '#991B1B'})

        for col in SCORE_COLS:
            rules.append({'if': {'filter_query': f'{{{col}}} >= 80', 'column_id': col},
                          'backgroundColor': '#DBEAFE', 'color': '#1E40AF',
                          'fontWeight': '600'})

        rules.append({'if': {'filter_query': '{Position_Rank} <= 3',
                             'column_id': 'Position_Rank'},
                      'backgroundColor': '#FCD34D', 'color': '#78350F',
                      'fontWeight': 'bold'})
        if dark:
            palette = {'#10B981':('#176449','#ffffff'),'#34D399':('#245b4d','#ffffff'),'#A7F3D0':('#31594c','#ffffff'),'#FEF3C7':('#695526','#ffffff'),'#FEE2E2':('#71363e','#ffffff'),'#DBEAFE':('#294b79','#ffffff'),'#FCD34D':('#806025','#ffffff')}
            for rule in rules:
                if rule.get('backgroundColor') in palette:
                    rule['backgroundColor'],rule['color']=palette[rule['backgroundColor']]
        return rules


    COLUMNS_CFG = build_columns()
    STYLE_RULES = build_style_rules()


    def layout(**_query_parameters):
        return html.Div([
            html.H1('Explorador', className='ss-title'),
            html.P(f'{len(df_all):,} registros en el dataset. Filtra y explora.',
                   className='ss-subtitle'),

            html.Div([
                html.Div([html.Label('Buscar jugador'), dcc.Input(id='exp-name', type='text', debounce=True, placeholder='Nombre del jugador', style={'width':'100%'})], className='ss-filter'),
                html.Div([html.Label('Liga'),
                          dcc.Dropdown(id='exp-liga', options=LIGAS, multi=True,
                                       placeholder='Todas')], className='ss-filter'),
                html.Div([html.Label('Temporada'),
                          dcc.Dropdown(id='exp-temp', options=TEMPORADAS, multi=True,
                                       placeholder='Todas')], className='ss-filter'),
                html.Div([html.Label('Familia'),
                          dcc.Dropdown(id='exp-fam', options=FAMILIAS, multi=True,
                                       placeholder='Todas')], className='ss-filter'),
                html.Div([html.Label('Edad'),
                          dcc.RangeSlider(id='exp-age', min=15, max=40, step=1,
                                          value=[15, 40],
                                          marks={15: '15', 20: '20', 25: '25',
                                                 30: '30', 35: '35', 40: '40'})],
                         className='ss-filter ss-filter-wide'),
                html.Div([html.Label('Minutos mínimos'),
                          dcc.Slider(id='exp-min', min=0, max=3000, step=100,
                                     value=0,
                                     marks={0: '0', 500: '500', 1000: '1k',
                                            2000: '2k', 3000: '3k'})],
                         className='ss-filter ss-filter-wide'),
            ], className='ss-filters-row'),

            html.Div(id='exp-kpis', style={'margin': '1rem 0'}),
            dash_table.DataTable(
                id='exp-table',
                columns=COLUMNS_CFG,
                data=[],
                sort_action='native',
                page_action='native',
                page_size=25,
                style_table={'overflowX': 'auto'},
                style_cell={'textAlign': 'left', 'padding': '8px 12px',
                            'fontSize': '0.875rem', 'minWidth': '70px'},
                style_header={'backgroundColor': '#2E86AB', 'color': 'white',
                              'fontWeight': '600'},
                style_data={'backgroundColor': 'var(--bg-card)', 'color': 'var(--text-main)'},
                style_data_conditional=STYLE_RULES,
                css=[{'selector': '.dash-cell', 'rule': 'overflow-wrap: anywhere;'}],
            ),
            html.P('Exportación deshabilitada en la Presentation Release para proteger los datos.', className='ss-disclosure'),
        ], className='ss-explorer')


    def _df_to_records(df, cols):
        df = df[cols].copy()
        for c in PCT_COLS + SCORE_COLS:
            if c in df.columns:
                df[c] = pd.to_numeric(df[c], errors='coerce').round(1)
        for c in ('Age', 'Position_Rank'):
            if c in df.columns:
                df[c] = pd.to_numeric(df[c], errors='coerce')
        records = []
        for _, row in df.iterrows():
            r = row.to_dict()
            if isinstance(r.get('Liga_Nombre'), str) and r['Liga_Nombre']:
                r['Liga_Nombre'] = league_emoji(r['Liga_Nombre'])
            r = {k: (None if pd.isna(v) else v) for k, v in r.items()}
            records.append(r)
        return records


    @callback(
        Output('exp-table', 'data'),
        Output('exp-kpis', 'children'),
        Input('exp-liga', 'value'),
        Input('exp-temp', 'value'),
        Input('exp-fam', 'value'),
        Input('exp-age', 'value'),
        Input('exp-min', 'value'),
        Input('exp-name', 'value'),
    )
    def filtrar(ligas, temps, fams, age_range, min_min, name=None):
        df = df_all.copy()
        if name and name.strip():
            df = df[df['Player'].astype('string').str.contains(name.strip(), case=False, regex=False, na=False)]
        if ligas:
            df = df[df['Liga_Nombre'].isin(ligas)]
        if temps:
            df = df[df['Temporada'].astype(str).isin(temps)]
        if fams:
            df = df[df['Primary_Position'].isin(fams)]
        if age_range:
            age = df['Age'].apply(parse_age) if 'Age' in df.columns else None
            if age is not None:
                df = df[(age >= age_range[0]) & (age <= age_range[1])]
        if min_min and 'Playing_Time_Min' in df.columns:
            mins = pd.to_numeric(df['Playing_Time_Min'], errors='coerce')
            df = df[mins >= min_min]

        cols = [c for c in COLS_VISIBLES if c in df.columns]
        data = _df_to_records(df, cols)

        # Top de la primera familia por rating
        if fams and len(fams) == 1:
            ranked = df.dropna(subset=['Position_Rating']).nlargest(1, 'Position_Rating')
            top = ranked.iloc[0] if not ranked.empty else None
            extra = (f'  ·  🏆 Mejor de la familia: {top["Player"]} '
                     f'({top["Position_Rating"]:.1f})') if top is not None else ''
        else:
            extra = ''

        kpis = html.Div([
            html.Span(f'📊 {len(df):,} registros filtrados',
                      style={'fontWeight': '600'}),
            html.Span(f'  ·  {df["Player"].nunique():,} nombres distintos (no identidades verificadas)',
                      style={'color': 'var(--text-muted)', 'marginLeft': '1rem'}),
            html.Span(extra, style={'color': '#059669', 'marginLeft': '1rem'}),
        ])
        return data, kpis



    @callback(Output('exp-table','style_data_conditional'), Input('ss-shell','className'))
    def explorer_theme(theme):
        return build_style_rules(theme == 'theme-dark')

