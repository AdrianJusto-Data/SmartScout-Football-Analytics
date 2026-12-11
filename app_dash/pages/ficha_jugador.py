"""Ficha de jugador: radar + Top-3 roles + similares + histórico de mercado."""
from utils.real_presentation import independent_mode
if independent_mode():
    import dash
    from utils.real_presentation import page_layout, register_callbacks
    dash.register_page(__name__, path="/ficha", name="Ficha jugador")
    def layout(**query):
        return page_layout("profile", **query)
    register_callbacks("profile")
else:
    import sys
    import os
    from urllib.parse import urlencode
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

    import dash
    import numpy as np
    import pandas as pd
    import plotly.graph_objects as go
    from dash import html, dcc, callback, Input, Output, clientside_callback

    def _grafico_xai(row, rol_asignado):
        """Muestra las 3 features que más aportaron a la similitud."""
        from utils.similitud import ROLES_CONFIG, normalizar_nombre, FEATURES_INFO
    
        # Obtenemos el centroide del rol
        config = ROLES_CONFIG.get(rol_asignado)
        if not config: return html.Div()
    
        modelos = {normalizar_nombre(m) for m in config['modelos']}
        df_rol = df[df['_pn'].isin(modelos)]
        centroide = df_rol[FEATURES_RADAR].mean()
    
        # Calculamos la contribución (Diferencia absoluta * valor del jugador)
        contribuciones = []
        for f in FEATURES_RADAR:
            val_jugador = row[f]
            val_rol = centroide[f]
            contribuciones.append((FEATURES_INFO[f]['nombre'], val_jugador, val_rol, val_jugador - val_rol))
        
        # Ordenamos por diferencia absoluta y cogemos las 3 mejores
        contribuciones.sort(key=lambda x: abs(x[3]), reverse=True)
        top_3 = contribuciones[:3]
    
        # Creamos el gráfico de barras
        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=[t[0] for t in top_3],
            x=[t[3] for t in top_3],
            orientation='h',
            marker_color=['#10B981' if t[3] > 0 else '#EF4444' for t in top_3],
            text=[f"{t[3]:+.1f} vs media" for t in top_3],
            textposition='auto'
        ))
        fig.update_layout(
            title=f"¿Por qué es {rol_asignado}? (Top 3 diferencias clave)",
            xaxis_title="Diferencia vs la media del rol",
            height=250,
            margin=dict(l=0, r=0, t=40, b=0),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font={'color': 'var(--text-main)'}
        )
        return dcc.Graph(figure=fig, config={'displayModeBar': False})

    from utils.carga_datos import (
        cargar_final_preparado, league_emoji, normalize_similarity, cargar_predicciones_valor
    )
    from utils.similitud import (
        FEATURES, FEATURES_INFO, vector_de_jugador, buscar_similares, calcular_position_rating
    )

    dash.register_page(__name__, path='/ficha', name='Ficha jugador')

    df = cargar_final_preparado().copy()
    df['Position_Rating'] = calcular_position_rating(df)
    FEATURES_RADAR = [f for f in FEATURES if f not in ('SCA90_pct', 'GCA90_pct', 'Crs90_pct', 'Off90_pct')]
    PLAYERS = sorted(df['Player'].dropna().unique())


    def _fmt_eur(v):
        if pd.isna(v) or v <= 0: return '—'
        if v >= 1_000_000: return f'{v/1_000_000:.2f} M€'
        if v >= 1_000: return f'{v/1_000:.0f} k€'
        return f'{v:.0f} €'


    def layout(**_query_parameters):
        return html.Div([
            html.H1('Ficha de jugador', className='ss-title'),
            html.P('Selecciona un jugador para ver su perfil y similares.', className='ss-subtitle'),
        
            # Barra de búsqueda y botón PDF
            html.Div([
                dcc.Dropdown(
                    id='ficha-player',
                    value=_query_parameters.get('player') if isinstance(_query_parameters.get('player'), str) and _query_parameters.get('player') in PLAYERS else None,
                    options=[{'label': p, 'value': p} for p in PLAYERS],
                    placeholder='Busca un jugador...',
                    searchable=True,
                    style={'flex': '1'}
                ),
                html.Button('Imprimir ficha sintética', id='btn-export-pdf', disabled=os.environ.get('SMARTSCOUT_SYNTHETIC_DEMO') != '1', 
                            style={'marginLeft': '1rem', 'padding': '0.5rem 1rem', 'background': '#10B981', 'color': 'white', 'border': 'none', 'borderRadius': '8px', 'cursor': 'pointer', 'fontWeight': 'bold'})
            ], style={'display': 'flex', 'marginBottom': '2rem'}),
        
            dcc.Loading(html.Div(id='ficha-content')),
        ])


    def _grafico_polar(row):
        """Gráfico de área polar estilo 'Pizza'."""
        vals = [float(row[f]) for f in FEATURES_RADAR]
        labels = [FEATURES_INFO[f]['nombre'] for f in FEATURES_RADAR]
    
        fig = go.Figure(go.Barpolar(
            r=vals,
            theta=labels,
            marker_color=vals,
            marker_colorscale='Blues',
            marker_line_color='rgba(0,0,0,0)',
            opacity=0.85
        ))
        fig.update_layout(
            polar=dict(
                # Usamos un gris claro y dorado que se ven bien en ambos temas
                radialaxis=dict(visible=True, range=[0, 100], color='#94A3B8'), 
                angularaxis=dict(color='#94A3B8', tickfont=dict(size=11, color='#94A3B8'))
            ),
            showlegend=False, 
            margin=dict(l=40, r=40, t=20, b=40), 
            height=420,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        return fig


    def _barra_stat(nombre, valor, pct):
        return html.Div([
            html.Div([
                html.Span(nombre, style={'fontWeight': '500', 'fontSize': '0.9rem', 'color': 'var(--text-main)'}),
                html.Span(f"{valor:.2f}", style={'float': 'right', 'fontWeight': '700', 'color': 'var(--primary)'})
            ], style={'marginBottom': '6px'}),
            html.Div([
                html.Div(style={'width': f'{pct}%', 'backgroundColor': 'var(--accent)', 'height': '6px', 'borderRadius': '3px'})
            ], style={'width': '100%', 'backgroundColor': 'var(--border-color)', 'borderRadius': '3px', 'height': '6px'})
        ], style={'marginBottom': '1.2rem'})


    def _similares(row):
        try:
            vec, _ = vector_de_jugador(df, row['Player'])
            res = buscar_similares(df, vec, top_n=8, excluir_norm=row['_pn'])
            if res.empty: return html.P('Sin similares.')
        
            res = res.sort_values('Similitud_pct', ascending=False)
            sims_norm = normalize_similarity(res['Similitud_pct'].tolist())
            filas = []
            for (_, r), sim in zip(res.iterrows(), sims_norm):
                filas.append(html.Tr([
                    html.Td(r['Player'], style={'fontWeight': '600'}),
                    html.Td(r.get('Age', '')),
                    html.Td(r.get('Squad', '')),
                    html.Td(league_emoji(r.get('Liga_Nombre', ''))),
                    html.Td(r.get('Primary_Position', '')),
                    html.Td(f'{sim:.1f}%', style={'textAlign': 'right', 'color': 'var(--primary)', 'fontWeight': '600'}),
                ]))
            return html.Table([
                html.Thead(html.Tr([html.Th(h) for h in ['Jugador', 'Edad', 'Equipo', 'Liga', 'Familia', 'Similitud']])),
                html.Tbody(filas),
            ], className='ss-table')
        except Exception as e:
            return html.P('No se pudieron calcular perfiles similares.', style={'color': '#EF4444'})


    def _top3(row):
        filas = []
        for i in (1, 2, 3):
            rol = row.get(f'TopRole{i}', '')
            score = row.get(f'TopRole{i}_Score', None)
            if rol and pd.notna(score):
                filas.append(html.Tr([
                    html.Td(f'#{i}'),
                    html.Td(rol, style={'fontWeight': '600'}),
                    html.Td(f'{float(score):.1f}%', style={'textAlign': 'right', 'color': 'var(--primary)'}),
                ]))
        if not filas: return html.P('Sin roles asignados.')
        return html.Table([
            html.Thead(html.Tr([html.Th('#'), html.Th('Rol'), html.Th('Similitud')])),
            html.Tbody(filas),
        ], className='ss-table')


    @callback(Output('ficha-content', 'children'), Input('ficha-player', 'value'))
    def render_ficha(player):
        if not player:
            return html.P('Selecciona un jugador para empezar.', style={'color': 'var(--text-muted)'})
        from utils.presentation_identity import safe_reference
        if not safe_reference(df, player):
            return html.P('Referencia ausente o ambigua; selecciona otra hasta disponer del contrato de identidad.')
        sub = df[df['Player'] == player]
        if sub.empty:
            return html.P('Jugador no encontrado.', style={'color': '#EF4444'})
    
        sub = sub.sort_values('Playing_Time_Min', ascending=False)
        row = sub.iloc[0]

        # ── 1. KPIs Principales ─────────────────────────────────────────
        kpis = [
            html.Div([html.Div(f'{row.get("Age", "—")}', className='value'), html.Div('Edad', className='label')], className='ss-kpi'),
            html.Div([html.Div(f'{int(float(row.get("Playing_Time_Min", 0)))}', className='value'), html.Div('Minutos', className='label')], className='ss-kpi'),
            html.Div([html.Div(f'{row.get("Primary_Position", "—")}', className='value', style={'fontSize': '1.25rem'}), html.Div('Familia', className='label')], className='ss-kpi'),
            html.Div([html.Div(f'{row.get("altura_cm", "—")} cm', className='value'), html.Div('Altura', className='label')], className='ss-kpi'),
            html.Div([html.Div(f'{row.get("Final_Score", "—")}', className='value'), html.Div('Final Score', className='label')], className='ss-kpi'),
            html.Div([html.Div(f'{row.get("Position_Rating", "—")}', className='value'), html.Div('Rating', className='label')], className='ss-kpi'),
        ]

        info_card = html.Div([
            html.H2(row['Player'], style={'margin': 0, 'fontSize': '2rem', 'color': 'var(--primary)'}),
            html.Div(kpis, className='ss-kpi-grid', style={'marginTop': '1.5rem'}),
        ], className='ss-card')

        # ── 2. Histórico de Valores de Mercado (NUEVO) ──────────────────
        historial = sub.sort_values('Temporada')
        tarjetas_hist = []
        for _, h_row in historial.iterrows():
            if pd.notna(h_row.get('valor_mercado_eur')):
                tarjetas_hist.append(html.Div([
                    html.Div(_fmt_eur(h_row['valor_mercado_eur']), className='value', style={'fontSize': '1.25rem', 'color': '#F59E0B'}),
                    html.Div(h_row['Temporada'], className='label')
                ], className='ss-kpi'))
            
        # Añadir predicciones futuras al bloque
        predicciones = cargar_predicciones_valor()
        if not predicciones.empty and 'Player_ID' in row:
            match = predicciones[predicciones['Player_ID'] == row['Player_ID']]
            if not match.empty:
                m = match.iloc[0]
                val_actual = row.get('valor_mercado_eur', 0)
                for i, col in enumerate(['Pred_1y_pct', 'Pred_2y_pct', 'Pred_3y_pct'], 1):
                    if col in m and pd.notna(m[col]):
                        pred_v = float(val_actual) * (1 + float(m[col]))
                        color = '#10B981' if m[col] > 0 else '#EF4444'
                        tarjetas_hist.append(html.Div([
                            html.Div(_fmt_eur(pred_v), className='value', style={'fontSize': '1.25rem', 'color': color}),
                            html.Div(f'Proyección {i} año(s)', className='label')
                        ], className='ss-kpi'))

        historial_card = html.Div([
            html.H3('Valoraciones de mercado disponibles', style={'marginTop': 0, 'marginBottom': '1rem', 'color': 'var(--text-main)'}),
            html.Div(tarjetas_hist, className='ss-kpi-grid')
        ], className='ss-card')

        # ── 3. Perfil de Rendimiento (Radar + Barras) ───────────────────
        radar_card = html.Div([
            html.H3('Perfil de rendimiento', style={'marginTop': 0, 'marginBottom': '1.5rem', 'color': 'var(--text-main)'}),
            html.Div([
                # Columna Izquierda: Polar Bar
                html.Div([
                    dcc.Graph(figure=_grafico_polar(row), config={'displayModeBar': False})
                ], style={'flex': '1', 'minWidth': '300px'}),
            
                # Columna Derecha: Barras reales
                html.Div([
                    html.H4('Métricas Destacadas', style={'marginTop': 0, 'color': 'var(--text-muted)', 'fontSize': '1rem', 'marginBottom': '1.5rem'}),
                    _barra_stat('Goles / 90', row.get('Gls90', 0), row.get('Gls90_pct', 0)),
                    _barra_stat('Asistencias / 90', row.get('Ast90', 0), row.get('Ast90_pct', 0)),
                    _barra_stat('Tiros a puerta / 90', row.get('SoT90', 0), row.get('SoT90_pct', 0)),
                    _barra_stat('Intercepciones / 90', row.get('Int90', 0), row.get('Int90_pct', 0)),
                    _barra_stat('Entradas ganadas / 90', row.get('TklW90', 0), row.get('TklW90_pct', 0)),
                ], style={'flex': '1', 'minWidth': '300px', 'paddingLeft': '2rem'})
            ], style={'display': 'flex', 'gap': '2rem', 'flexWrap': 'wrap', 'alignItems': 'center'})
        ], className='ss-card')

        # ── 4. Roles y Similares ────────────────────────────────────────
        top3 = html.Div([
            html.H3('Top-3 roles', style={'marginTop': 0}),
            _top3(row),
            _grafico_xai(row, row.get('TopRole1', ''))
        ], className='ss-card')

        similares = html.Div([
            html.H3('Jugadores similares', style={'marginTop': 0}),
            _similares(row),
        ], className='ss-card')

        return html.Div([info_card, html.Div([dcc.Link('Comparar este jugador', href='/comparador?'+urlencode({'player':player}), className='ss-cta'), dcc.Link('Buscar perfiles similares', href='/similitud?'+urlencode({'player':player}), className='ss-cta')], className='ss-context-actions'), historial_card, radar_card, top3, similares])


    # Callback para Exportar PDF
    clientside_callback(
        """
        function(n_clicks) {
            if (n_clicks && !document.getElementById('btn-export-pdf').disabled) { window.print(); }
            return 'Imprimir ficha sintética';
        }
        """,
        Output('btn-export-pdf', 'children'),
        Input('btn-export-pdf', 'n_clicks'),
        prevent_initial_call=True
    )
