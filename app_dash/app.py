"""SmartScout · App Dash (Fase 08)."""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from smartscout_data.integration.scouting_v2 import enabled
FLAGS = (os.environ.get('SMARTSCOUT_SYNTHETIC_DEMO'), os.environ.get('SMARTSCOUT_DASH_NEXT'))
from utils.real_presentation import independent_mode, require_safe_mode
require_safe_mode()
INDEPENDENT = independent_mode()
NEXT = enabled(*FLAGS) and not INDEPENDENT
import dash
from dash import Dash, html, dcc, Input, Output, State, callback, ALL

app = Dash(
    __name__,
    use_pages=True,
    pages_folder='' if INDEPENDENT else 'pages',
    title='SmartScout — Scouting por similitud',
    suppress_callback_exceptions=True,
)

if INDEPENDENT:
    import importlib
    for module in ('home', 'explorador', 'ficha_jugador', 'comparador', 'similitud'):
        page = importlib.import_module('pages.' + module)
        # Manual discovery bypasses Dash's automatic layout registration.
        dash.page_registry[page.__name__]['layout'] = page.layout

NAV_ITEMS = [
    ('/', 'Inicio'),
    ('/explorador', 'Explorador'),
    ('/recomendaciones', 'Recomendaciones'),
    ('/ficha', 'Ficha jugador'),
    ('/comparador', 'Comparador'),
    ('/similitud', 'Similitud'),
    ('/cross-section', 'Cross-section'),
    ('/promesas', 'Top promesas'),
    ('/metodologia', 'Metodología'),
]

if INDEPENDENT:
    NAV_ITEMS = [item for item in NAV_ITEMS if item[0] in ('/', '/explorador', '/ficha', '/comparador', '/similitud')]
RENDERED_NAV = NAV_ITEMS + ([('/scouting-v2', 'Scouting V2')] if NEXT else [])

EXPANSION = INDEPENDENT and os.environ.get('SMARTSCOUT_SYNTHETIC_DEMO') == '1' and os.environ.get('SMARTSCOUT_EXPANSION_PREVIEW') == '1'

@app.server.before_request
def block_disabled_expansion():
    from flask import request, abort
    if not EXPANSION and request.path == '/_dash-update-component':
        payload = request.get_json(silent=True) or {}
        if isinstance(payload, dict) and 'exp-' in str(payload.get('output', '')):
            abort(404)

if not NEXT:
    @app.server.before_request
    def block_disabled_scouting():
        from flask import request, abort
        if request.path.rstrip('/') == '/scouting-v2' or (INDEPENDENT and request.path.rstrip('/') in ('/recomendaciones', '/cross-section', '/promesas', '/metodologia')):
            abort(404)
        if request.path == '/_dash-update-component':
            payload = request.get_json(silent=True) or {}
            if isinstance(payload, dict) and 'dn-' in str(payload.get('output', '')):
                abort(404)

app.layout = html.Div(id='ss-shell', className='theme-light', children=[
    
    dcc.Location(id='url', refresh=False),
    
    html.Div('DEMO SINTÉTICA — perfiles ficticios', role='status', style={'padding':'8px','textAlign':'center','fontWeight':'bold'}) if os.environ.get('SMARTSCOUT_SYNTHETIC_DEMO') == '1' else None,
    # Barra de Navegación
    html.Nav([
        dcc.Link('SmartScout', href='/', className='brand'),
        html.Div([
            *[dcc.Link(label, href=path, id={'type': 'ss-nav', 'path': path}) for path, label in RENDERED_NAV],
            html.Button('Modo oscuro', id='theme-toggle-btn', className='theme-toggle-btn', n_clicks=0)
        ], className='ss-nav-links')
    ], className='ss-navbar'),

    # Contenedor Principal
    html.Div(
        id='main-wrapper',
        className='ss-main-wrapper',
        children=[
            html.Div(dash.page_container, className='ss-container', id='ss-page-content')
        ]
    )
])

@callback(Output('ss-page-content','style'), Input('url','pathname'))
def scouting_width(pathname):
    return {'width':'96%','maxWidth':'none','margin':'0 auto','boxSizing':'border-box'} if (NEXT and pathname == '/scouting-v2') or pathname == '/explorador' else {}

# Callback para cambiar el tema
@callback(
    Output('ss-shell', 'className'),
    Output('theme-toggle-btn', 'children'),
    Input('theme-toggle-btn', 'n_clicks'),
    State('ss-shell', 'className')
)
def toggle_theme(n_clicks, current_class):
    if n_clicks % 2 == 1: # Si el número de clics es impar, modo oscuro
        return 'theme-dark', 'Modo claro'
    return 'theme-light', 'Modo oscuro'

@callback(Output({'type': 'ss-nav', 'path': ALL}, 'className'), Input('url', 'pathname'))
def active_navigation(pathname):
    return ['ss-nav-active' if item['id']['path'] == pathname else '' for item in dash.ctx.outputs_list]

server = app.server

if __name__ == '__main__':
    app.run(debug=False, port=8050)