"""Presentation hub: descriptive counts, no unsupported performance claims."""
from utils.real_presentation import independent_mode
if independent_mode():
    import dash
    from utils.real_presentation import page_layout, register_callbacks
    dash.register_page(__name__, path="/", name="Inicio")
    def layout(**query):
        return page_layout("home", **query)
    register_callbacks("home")
else:
    import dash
    from dash import html, dcc
    from utils.carga_datos import cargar_final, cargar_top_promesas
    from utils.similitud import ROLES_CONFIG, FEATURES

    dash.register_page(__name__, path='/', name='Inicio')

    MODULES = [
        ('Explorador', 'Segmenta el universo por competición, edad y posición.', '/explorador'),
        ('Similitud', 'Busca perfiles estadísticos próximos a un jugador o rol.', '/similitud'),
        ('Ficha jugador', 'Consulta rendimiento, roles y valoraciones disponibles.', '/ficha'),
        ('Comparador', 'Contrasta dos perfiles mediante percentiles y métricas.', '/comparador'),
        ('Recomendaciones', 'Construye una lista de candidatos según criterios de búsqueda.', '/recomendaciones'),
        ('Cross-section', 'Explora distribuciones y relaciones entre métricas.', '/cross-section'),
        ('Top promesas', 'Consulta el ranking de jóvenes según los datos disponibles.', '/promesas'),
        ('Scouting V2', 'Ejecuta M2–M4 y explora M8, M14 y M16 en el centro de decisión.', '/scouting-v2'),
        ('Metodología', 'Revisa el método, sus supuestos y limitaciones.', '/metodologia'),
    ]

    def layout(**_query_parameters):
        import os
        df = cargar_final()
        prospects = cargar_top_promesas()
        def stat(value, label, detail):
            return html.Div([html.Div(value, className='value'),
                             html.Div(label, className='label'), html.Small(detail)], className='ss-kpi')
        leagues = df['Liga_Nombre'].nunique() if 'Liga_Nombre' in df else None
        return html.Div([
            html.Div([
                html.P('FOOTBALL INTELLIGENCE / PRESENTATION', className='ss-eyebrow'),
                html.H1('Encuentra el perfil que necesita tu equipo', className='ss-title'),
                html.P('Identifica, compara y evalúa perfiles mediante analítica de fútbol y similitud estadística.', className='ss-subtitle'),
                dcc.Link('Buscar jugadores', href='/explorador', className='ss-cta'),
                dcc.Link('Comparar perfiles', href='/comparador', className='ss-cta', style={'marginLeft':'12px'}),
            ], className='ss-hero'),
            html.Div([
                stat(f'{len(df):,}', 'Registros', 'No equivale a jugadores únicos'),
                stat(str(leagues) if leagues is not None else '—', 'Competiciones', 'Cobertura del dataset cargado'),
                stat(str(len(FEATURES)), 'Métricas', 'Motor de similitud'),
                stat(str(len(ROLES_CONFIG)), 'Roles', 'Configuración del motor'),
            ], className='ss-kpi-grid'),
            html.H2('Herramientas de scouting', className='ss-section-title'),
            html.Div([dcc.Link(html.Div([html.H3(name), html.P(detail), html.Span('Abrir módulo →', className='ss-module-link')]), href=path, className='home-card ss-module') for name, detail, path in MODULES if path != '/scouting-v2' or os.environ.get('SMARTSCOUT_DASH_NEXT')=='1'], className='ss-module-grid'),
            html.Div([html.H2('Resultados del proyecto'),html.P('Evaluación histórica privada · cifras del estudio, no registros de la demostración.'),html.Div([stat('3.071.395','Eventos de entrada','Procesamiento y calidad'),stat('2.690','Perfiles derivados','Evaluación 2017/18'),stat('5.645','Comparaciones','M2, M3 y M4'),stat('240','Pruebas canónicas','Controles aceptados en desarrollo')],className='ss-kpi-grid')],className='ss-card'),
            html.P('Proyecto académico de apoyo a decisiones. Los resultados no constituyen garantías de rendimiento, precio de fichaje ni evolución futura.', className='ss-disclosure'),
        ])

