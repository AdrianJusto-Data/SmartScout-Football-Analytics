"""Comparador de dos jugadores: radar y tabla detallada."""
from utils.real_presentation import independent_mode
if independent_mode():
    import dash
    from utils.real_presentation import page_layout, register_callbacks
    dash.register_page(__name__, path="/comparador", name="Comparador")
    def layout(**query):
        return page_layout("compare", **query)
    register_callbacks("compare")
else:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

    import dash
    import numpy as np
    import pandas as pd
    import plotly.graph_objects as go
    from dash import html, dcc, callback, Input, Output

    from utils.carga_datos import cargar_final_preparado
    from utils.similitud import FEATURES_INFO, calcular_position_rating

    dash.register_page(__name__, path='/comparador', name='Comparador')

    df_all = cargar_final_preparado().copy()
    df_all['Position_Rating'] = calcular_position_rating(df_all)
    PLAYERS = sorted(df_all['Player'].dropna().unique())

    FEATURES_RADAR = [f for f in FEATURES_INFO.keys() if f not in ('SCA90_pct', 'GCA90_pct')]

    # Métricas donde "menos es mejor" (el percentil ya viene invertido en el dataset)
    FEATURES_INVERSAS = {'Fls90_pct', 'CrdY90_pct', 'CrdR90_pct'}


    def _label(f):
        """Nombre + sufijo ↓ si la métrica es inversa."""
        base = FEATURES_INFO[f]['nombre']
        return f"{base} ↓" if f in FEATURES_INVERSAS else base


    def _get_row(name):
        sub = df_all[df_all['Player'] == name]
        if sub.empty:
            return None
        return sub.sort_values('Playing_Time_Min', ascending=False).iloc[0]


    def _fmt(val):
        return f"{val:.1f}" if pd.notna(val) else '—'


    def layout(**_query_parameters):
        return html.Div([
            html.H1('Comparador de jugadores', className='ss-title'),
            html.P('Compara dos jugadores en detalle, métrica a métrica. '
                   'Las métricas marcadas con ↓ indican que menos es mejor '
                   '(faltas, amarillas, rojas).',
                   className='ss-subtitle'),
            html.Div([
                html.Div([
                    html.Label('Jugador A', style={'fontWeight': '600', 'marginBottom': '0.5rem', 'color': 'var(--text-muted)'}),
                    dcc.Dropdown(
                        id='comp-a',
                        options=[{'label': p, 'value': p} for p in PLAYERS],
                        value=_query_parameters.get('player') if isinstance(_query_parameters.get('player'), str) and _query_parameters.get('player') in PLAYERS else (PLAYERS[0] if PLAYERS else None),
                        searchable=True,
                    ),
                ], style={'flex': '1', 'minWidth': '0'}),  # flex:1 y minWidth:0 para que ocupen exactamente la mitad
            
                html.Div([
                    html.Label('Jugador B', style={'fontWeight': '600', 'marginBottom': '0.5rem', 'color': 'var(--text-muted)'}),
                    dcc.Dropdown(
                        id='comp-b',
                        options=[{'label': p, 'value': p} for p in PLAYERS],
                        value=next((p for p in PLAYERS if p != (_query_parameters.get('player') if isinstance(_query_parameters.get('player'), str) and _query_parameters.get('player') in PLAYERS else (PLAYERS[0] if PLAYERS else None))), None),
                        searchable=True,
                    ),
                ], style={'flex': '1', 'minWidth': '0'}),
            
            ], style={'display': 'flex', 'gap': '2rem', 'marginBottom': '3rem'}),
            dcc.Loading(html.Div(id='comp-content')),
        ])



    def _info_card(row, color):
        return html.Div([
            html.H3(row['Player'], style={'margin': '0 0 0.5rem 0', 'color': color}),
            html.P(f"{row.get('Squad', '—')} · {row.get('Primary_Position', '—')}",
                   style={'margin': '0', 'fontWeight': '600'}),
            html.P(f"{row.get('Age', '—')} años · {row.get('Temporada', '—')}",
                   style={'color': '#6B7280', 'margin': '0.25rem 0'}),
            html.P([
                html.Span('Final Score: ', style={'fontWeight': '600'}),
                html.Span(_fmt(row.get('Final_Score'))),
                html.Span('  ·  Position Rating: ', style={'fontWeight': '600', 'marginLeft': '1rem'}),
                html.Span(_fmt(row.get('Position_Rating'))),
            ], style={'margin': '0', 'fontSize': '0.875rem'})
        ], style={'flex': '1', 'textAlign': 'center', 'padding': '1rem',
                  'background': 'white', 'borderRadius': '12px',
                  'boxShadow': '0 1px 3px rgba(0,0,0,0.06)'})


    def _radar(row_a, row_b, mode='pct'):
        fig = go.Figure()
        if mode == 'pct':
            feats = FEATURES_RADAR
            labels = [_label(f) for f in feats]
            vals_a = [float(row_a[f]) for f in feats]
            vals_b = [float(row_b[f]) for f in feats]
            r_max = 100
            title = 'Percentiles (0–100, mayor = mejor)'
        else:
            feats = [f.replace('_pct', '') for f in FEATURES_RADAR]
            labels = [_label(f + '_pct') for f in feats]
            vals_a = [float(row_a[f]) if f in row_a else 0 for f in feats]
            vals_b = [float(row_b[f]) if f in row_b else 0 for f in feats]
            r_max = max(max(vals_a), max(vals_b)) * 1.1 if max(vals_a + vals_b) > 0 else 1
            title = 'Métricas reales (escalas distintas)'

        fig.add_trace(go.Scatterpolar(
            r=vals_a + [vals_a[0]], theta=labels + [labels[0]],
            fill='toself', name=row_a['Player'],
            line=dict(color='#193b60', width=2),
            fillcolor='rgba(46,134,171,0.2)'
        ))
        fig.add_trace(go.Scatterpolar(
            r=vals_b + [vals_b[0]], theta=labels + [labels[0]],
            fill='toself', name=row_b['Player'],
            line=dict(color='#b58227', width=2),
            fillcolor='rgba(241,143,1,0.2)'
        ))
        fig.update_layout(
            font=dict(size=14),
            polar=dict(radialaxis=dict(visible=True, range=[0, r_max])),
            showlegend=True, margin=dict(l=40, r=40, t=40, b=40), height=450,
            title=dict(text=title, x=0.5)
        )
        return fig


    def _delta_bars(row_a, row_b):
        feats = FEATURES_RADAR
        labels = [_label(f) for f in feats]
        deltas = [float(row_a[f]) - float(row_b[f]) for f in feats]

        indices = sorted(range(len(deltas)), key=lambda i: abs(deltas[i]), reverse=True)
        labels = [labels[i] for i in indices]
        deltas = [deltas[i] for i in indices]
        feats_ord = [feats[i] for i in indices]

        colors = ['#193b60' if d > 0 else '#b58227' for d in deltas]
        border_colors = ['#1E40AF' if f in FEATURES_INVERSAS else colors[i]
                         for i, f in enumerate(feats_ord)]

        fig = go.Figure(go.Bar(
            x=deltas, y=labels, orientation='h',
            marker_color=colors,
            marker_line_color=border_colors,
            marker_line_width=[3 if f in FEATURES_INVERSAS else 0 for f in feats_ord],
            text=[f"{d:+.1f}" for d in deltas],
            textposition='outside'
        ))
        fig.update_layout(
            title=f'Ventaja en percentiles: {row_a["Player"]} vs {row_b["Player"]}',
            xaxis_title=f'← Mejor {row_b["Player"]}  |  Mejor {row_a["Player"]} →',
            height=500,
            margin=dict(l=200, r=40, t=40, b=40),
            plot_bgcolor='#F7F9FB'
        )
        fig.add_vline(x=0, line_width=2, line_color='gray')
        return fig


    def _tabla_comparativa(row_a, row_b):
        rows = []
        for f in FEATURES_RADAR:
            real_f = f.replace('_pct', '')
            val_a = float(row_a[f])
            val_b = float(row_b[f])
            real_a = float(row_a.get(real_f, np.nan))
            real_b = float(row_b.get(real_f, np.nan))

            diff = val_a - val_b
            if not np.isfinite(diff):
                ganador = 'No comparable'
                delta_txt = '—'
            elif diff > 0:
                ganador = html.Span(f"🔵 {row_a['Player']}",
                                    style={'color': '#193b60', 'fontWeight': 'bold'})
                delta_txt = html.Span(f"+{diff:.1f}",
                                      style={'color': '#193b60', 'fontWeight': 'bold'})
            elif diff < 0:
                ganador = html.Span(f"🟠 {row_b['Player']}",
                                    style={'color': '#b58227', 'fontWeight': 'bold'})
                delta_txt = html.Span(f"{diff:.1f}",
                                      style={'color': '#b58227', 'fontWeight': 'bold'})
            else:
                ganador = "Empate"
                delta_txt = "0.0"

            rows.append(html.Tr([
                html.Td(_label(f), style={'fontWeight': '600'}),
                html.Td(f'{real_a:.2f}' if pd.notna(real_a) else '—', style={'textAlign': 'center'}),
                html.Td(f'{real_b:.2f}' if pd.notna(real_b) else '—', style={'textAlign': 'center'}),
                html.Td(f'{val_a:.1f}' if np.isfinite(val_a) else '—', style={'textAlign': 'center'}),
                html.Td(f'{val_b:.1f}' if np.isfinite(val_b) else '—', style={'textAlign': 'center'}),
                html.Td(delta_txt, style={'textAlign': 'center'}),
                html.Td(ganador, style={'textAlign': 'center'}),
            ]))

        return html.Div([
            html.Table([
                html.Thead(html.Tr([
                    html.Th('Métrica'),
                    html.Th(f'{row_a["Player"]} (real)', style={'textAlign': 'center'}),
                    html.Th(f'{row_b["Player"]} (real)', style={'textAlign': 'center'}),
                    html.Th(f'{row_a["Player"]} (pct)', style={'textAlign': 'center'}),
                    html.Th(f'{row_b["Player"]} (pct)', style={'textAlign': 'center'}),
                    html.Th('Delta (pct)', style={'textAlign': 'center'}),
                    html.Th('Mejor', style={'textAlign': 'center'}),
                ])),
                html.Tbody(rows)
            ], className='ss-table'),
            html.P([
                html.B('Nota: '),
                'Las métricas con ↓ (Faltas, Amarillas, Rojas) son inversas: ',
                'menos es mejor. El percentil mostrado ya está invertido para que ',
                'un valor más alto signifique mejor rendimiento, igual que en el resto de métricas.'
            ], style={'fontSize': '0.85rem', 'color': '#6B7280',
                      'marginTop': '0.75rem', 'fontStyle': 'italic'}),
        ])


    @callback(
        Output('comp-content', 'children'),
        Input('comp-a', 'value'),
        Input('comp-b', 'value'),
    )
    def render(player_a, player_b):
        if player_a and player_a == player_b:
            return html.P('Selecciona dos referencias distintas.')
        if not player_a or not player_b:
            return html.P('Selecciona dos jugadores.', style={'color': '#6B7280'})

        from utils.presentation_identity import safe_reference
        if not all(safe_reference(df_all, p) for p in (player_a, player_b)):
            return html.P('Referencia ausente o ambigua; selecciona otros perfiles.')
        row_a = _get_row(player_a)
        row_b = _get_row(player_b)

        if row_a is None or row_b is None:
            return html.P('Jugador no encontrado.', style={'color': '#EF4444'})

        return html.Div([
            html.Div([
                _info_card(row_a, '#193b60'),
                _info_card(row_b, '#b58227'),
            ], style={'display': 'flex', 'gap': '1rem', 'marginBottom': '1.5rem'}),

            html.Div([
                html.Div([dcc.Graph(figure=_radar(row_a, row_b, 'pct'),
                                    config={'displayModeBar': False})], style={'flex': '1'}),
            ], style={'display': 'flex', 'gap': '1rem', 'flexWrap': 'wrap'}),

            html.Div([dcc.Graph(figure=_delta_bars(row_a, row_b),
                                config={'displayModeBar': False})],
                     className='ss-card', style={'marginTop': '1.5rem'}),

            html.Div([
                html.H3('Comparativa detallada', style={'marginTop': '0'}),
                _tabla_comparativa(row_a, row_b)
            ], className='ss-card'),
        ])
