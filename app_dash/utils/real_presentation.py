"""SSDS-WY-1 synthetic candidate only. No external dataset access."""
import os
import math
import unicodedata
from utils.presentation_identity import canonical_record_id

KEY = ('source', 'season', 'competition_id', 'team_id', 'player_id')
METRICS = ('appearances','starts','minutes','goals','assists','shots','shots_on_target','passes','accurate_passes','crosses','interceptions','fouls','yellow_cards','red_cards')
TEXT = ('player_name','team_name','league_name')
FIELDS = set(KEY + METRICS + TEXT + ('position_group','age_years'))

def independent_mode():
    return os.environ.get('SMARTSCOUT_INDEPENDENT_MVP') == '1'

def require_safe_mode():
    if os.environ.get('SMARTSCOUT_SYNTHETIC_DEMO') != '1':
        raise RuntimeError('Real startup HOLD')

def validate_rows(rows):
    result = []
    seen = set()
    for raw in rows:
        if set(raw) != FIELDS or raw['source'] != 'wyscout' or raw['season'] != '2017/18':
            raise ValueError('SSDS-WY-1 schema mismatch')
        if any(not isinstance(raw[k], str) or not raw[k].strip() for k in TEXT):
            raise ValueError('Invalid label')
        if raw['position_group'] is not None and not isinstance(raw['position_group'], str):
            raise ValueError('Invalid position')
        for k in METRICS + ('age_years',):
            v = raw[k]
            if v is not None and (type(v) is not int or v < 0):
                raise ValueError('Invalid count')
        rid = canonical_record_id(raw)
        if rid in seen:
            raise ValueError('Duplicate canonical key')
        seen.add(rid)
        result.append(dict(raw, record_id=rid))
    return result

def fixture_rows():
    require_safe_mode()
    if not independent_mode():
        raise RuntimeError('Independent fixture mode required')
    rows = []
    for i, team in enumerate((101,102,103,104,105,106)):
        row = dict(source='wyscout', season='2017/18', competition_id=1+i%3,
                   team_id=team, player_id=1+i//2, player_name='Perfil ficticio '+str(i//2+1),
                   team_name='Equipo ficticio '+str(team), league_name='Liga ficticia '+str(1+i%3),
                   position_group=('DF','MF','FW')[i%3], age_years=None if i==0 else 20+i)
        row.update({k: i for k in METRICS})
        row.update(appearances=10+i, starts=8+i, minutes=720+i*90,
                   shots=10+i, shots_on_target=4+i, passes=100+i*10,
                   accurate_passes=80+i*8, assists=None if i==0 else i)
        rows.append(row)
    return validate_rows(rows)

def demo_rows():
    """Fictional UI examples; keep the six-record contract fixture unchanged."""
    rows = [{k:v for k,v in row.items() if k != 'record_id'} for row in fixture_rows()]
    for j in range(24):
        family = ('DF','MF','FW')[j % 3]
        i = j + 1
        shots = 9 + (i*7)%33
        on_target = 3 + (i*3)%(shots-2)
        passes = 170 + (i*31)%530
        minutes = 810 + (i*47)%800
        row = dict(source='wyscout', season='2017/18', competition_id=1+j%3,
                   team_id=201+j%6, player_id=101+j,
                   player_name=f'Perfil ficticio {j+4:02}', team_name=f'Equipo ficticio {201+j%6}',
                   league_name=f'Liga ficticia {1+j%3}', position_group=family,
                   age_years=19+j%11, appearances=20+j%7, starts=16+j%5,
                   minutes=minutes, goals=(i*2)%(on_target+1), assists=(i*5)%13,
                   shots=shots, shots_on_target=on_target, passes=passes,
                   accurate_passes=int(passes*(.65+(i%23)/100)), crosses=(i*7)%32,
                   interceptions=(i*11)%43, fouls=(i*3)%22, yellow_cards=i%6,
                   red_cards=i%2)
        rows.append(row)
    return validate_rows(rows)


def prepare_functional_rows(rows):
    """Prepare validated OD003 records for UI; does not activate a dataset."""
    from utils.od003_consumer import validate_rows as validate_functional
    return [dict(row, record_id=canonical_record_id(row), age_years=None)
            for row in validate_functional(rows)]

def select_record(rows, rid):
    if not isinstance(rid, str):
        return None
    matches = [r for r in rows if r['record_id'] == rid]
    return matches[0] if len(matches)==1 else None

def options(rows):
    return [{'label':r['player_name']+' · '+r['team_name']+' · '+r['season'], 'value':r['record_id']} for r in rows]

def filter_rows(rows, league=None, position=None, search=None):
    if search is not None and not isinstance(search, str):
        return []
    def normalize(value):
        return ''.join(c for c in unicodedata.normalize('NFKD', value.casefold()) if not unicodedata.combining(c))
    term = normalize((search or '').strip())
    return [r for r in rows if (not league or r['league_name']==league) and (not position or r['position_group']==position) and term in normalize(r['player_name'])]

def display(value):
    return 'Sin dato' if value is None else str(value)

SIM_FEATURES = ('goals','assists','shots','shots_on_target','passes','accurate_passes','crosses','interceptions','fouls')

def similarity_available():
    return independent_mode() and os.environ.get('SMARTSCOUT_SYNTHETIC_DEMO') == '1'

def similarity_rows(rows, rid):
    require_safe_mode()
    if not similarity_available():
        raise RuntimeError('Synthetic independent mode required')
    ref = select_record(rows, rid)
    def eligible(r):
        return (r['position_group'] is not None and
                type(r['minutes']) is int and r['minutes'] >= 450 and
                all(type(r[k]) is int and r[k] >= 0 for k in SIM_FEATURES))
    if ref is None or not eligible(ref):
        return [], [], 0
    cohort = [r for r in rows if eligible(r) and
              r['position_group'] == ref['position_group'] and r['season'] == ref['season']]
    maxima = {k: max(math.log1p(r[k]) for r in cohort) for k in SIM_FEATURES}
    features = [k for k in SIM_FEATURES if maxima[k] > 0]
    if len(features) < 3:
        return [], features, len(cohort)
    def vector(r):
        return [math.log1p(r[k])/maxima[k] for k in features]
    a = vector(ref)
    norm_a = math.sqrt(sum(x*x for x in a))
    results = []
    if norm_a:
        for r in cohort:
            if r['record_id'] == rid:
                continue
            b = vector(r)
            norm_b = math.sqrt(sum(x*x for x in b))
            if norm_b:
                score = min(1.0, max(0.0, sum(x*y for x,y in zip(a,b))/(norm_a*norm_b)))
                results.append((r, score))
    results.sort(key=lambda pair: (-pair[1], tuple(pair[0][k] for k in KEY)))
    return results, features, len(cohort)

def presentation_rows(*, mode="synthetic", path=None, expected_sha256=None):
    """Exclusive provider. OD003 staging is explicit; app startup remains HOLD."""
    if mode == "synthetic":
        if path is not None or expected_sha256 is not None:
            raise ValueError("Mixed source configuration")
        require_safe_mode()
        return demo_rows()
    if mode == "od003-staging":
        if os.environ.get("SMARTSCOUT_SYNTHETIC_DEMO") == "1":
            raise RuntimeError("OD003 cannot coexist with synthetic mode")
        if path is None or expected_sha256 is None:
            raise ValueError("OD003 path and trusted digest required")
        from utils.od003_local import load_rows
        return prepare_functional_rows(load_rows(path, expected_sha256))
    raise ValueError("Unknown presentation source")

POSITION_LABELS = {'DF':'Defensa','MF':'Centrocampista','MD':'Centrocampista','FW':'Delantero','GK':'Portero'}
def position_label(row):
    return POSITION_LABELS.get(row.get('position_group'), 'Sin posición')

OD003_LABELS = {
    'goals':'Goles','assists':'Asistencias','shots':'Tiros',
    'shots_on_target':'Tiros a puerta','passes':'Pases',
    'accurate_passes':'Pases precisos','crosses':'Centros',
    'interceptions':'Intercepciones','fouls':'Faltas',
    'yellow_cards':'Tarjetas amarillas','red_cards':'Tarjetas rojas',
    'shot_accuracy':'Precisión de tiro','conversion':'Conversión',
    'pass_accuracy':'Precisión de pase',
}
def kpi(value, label):
    from dash import html
    return html.Div([html.Div(str(value),className='value'),html.Div(label,className='label')], className='ss-kpi')

def panel(title, children):
    from dash import html
    return html.Section([html.H2(title), *children],className='ss-card')

def field(label, component):
    from dash import html
    return html.Div([html.Label(label), component],className='ss-filter')

def default_reference(rows):
    """Select a complete profile by default, never bypass the M1 eligibility contract."""
    for row in rows:
        if row.get('minutes',0) is not None and row['minutes'] >= 450 and all(type(row.get(k)) is int for k in SIM_FEATURES):
            return row['record_id']
    return rows[0]['record_id'] if rows else None

def page_layout(kind, *, staging_rows=None, **query):
    from dash import html, dcc
    rows = presentation_rows() if staging_rows is None else staging_rows
    private = staging_rows is not None
    if private and os.environ.get('SMARTSCOUT_SYNTHETIC_DEMO') == '1':
        raise RuntimeError('Staging rows cannot coexist with synthetic mode')
    opts = options(rows)
    selected = query.get('record')
    if selected is None:
        selected = default_reference(rows)
    elif select_record(rows, selected) is None:
        selected = None
    selected_row = select_record(rows, selected)
    counterpart = next((r['record_id'] for r in rows if r['record_id'] != selected and selected_row and r['position_group']==selected_row['position_group']), next((r['record_id'] for r in rows if r['record_id'] != selected),None))
    mode = 'Evaluación privada · datos históricos 2017/18' if private else 'M1 · demostración con perfiles ficticios'
    title = {'home':'Inteligencia futbolística','explorer':'Explorador de jugadores','profile':'Ficha de jugador','compare':'Comparador de jugadores','similarity':'Similitud de perfiles'}[kind]
    children = [html.Div([html.P(mode,className='ss-eyebrow'),html.H1(title,className='ss-title'),
        html.P('Actividad por 100 eventos aceptados y ratios; minutos no validados.' if private else 'Ejemplos didácticos de conteos de temporada; minutos nominales ficticios.',className='ss-subtitle')],className='ss-hero ss-analysis-hero')]
    if kind=='home':
        modules=[('Explorador','Busca por nombre, competición y posición.','/explorador'),('Ficha de jugador','Analiza actividad y eficiencia de un perfil.','/ficha'),('Comparador','Contrasta dos perfiles con las mismas unidades.','/comparador'),('Similitud','Compara perfiles mediante coseno y navega al detalle.','/similitud')]
        children += [html.Div([kpi(f'{len(rows):,}','Registros'),kpi(f'{len({r["player_id"] for r in rows}):,}','Jugadores únicos'),kpi(len({r['competition_id'] for r in rows}),'Competiciones'),kpi('M2–M4' if private else 'M1','Motor de similitud')],className='ss-kpi-grid'),
            html.H2('Herramientas de análisis',className='ss-section-title'),
            html.Div([dcc.Link(html.Div([html.H3(n),html.P(d),html.Span('Abrir módulo →',className='ss-module-link')]),href=url,className='home-card ss-module') for n,d,url in modules],className='ss-module-grid')]
        if private:
            children += [panel('Resultados del proyecto',[html.Div([kpi('3.071.395','Eventos de entrada'),kpi('2.832.753','Eventos aceptados'),kpi('1.914','Perfiles elegibles'),kpi('5.645','Comparaciones científicas')],className='ss-kpi-grid'),html.P('Evaluación histórica descriptiva; las métricas no son predicciones de rendimiento.')])]
    elif kind=='explorer':
        children += [html.Div([field('Jugador',dcc.Input(id='ind-search',type='text',placeholder='Buscar por nombre',debounce=True,style={'width':'100%'})),
            field('Competición',dcc.Dropdown(id='ind-league',options=sorted({r['league_name'] for r in rows}),placeholder='Todas')),
            field('Posición',dcc.Dropdown(id='ind-position',options=[{'label':POSITION_LABELS.get(k,k),'value':k} for k in sorted({r['position_group'] for r in rows if r['position_group']})],placeholder='Todas'))],className='ss-filters-row'),
            html.Div(id='ind-results',role='status', **{'aria-live':'polite'})]
    elif kind=='profile':
        children += [html.Div([field('Jugador',dcc.Dropdown(id='ind-profile',options=opts,value=selected))],className='ss-filters-row'),html.Div(id='ind-profile-result')]
    elif kind=='compare':
        children += [html.Div([field('Jugador A',dcc.Dropdown(id='ind-a',options=opts,value=selected)),field('Jugador B',dcc.Dropdown(id='ind-b',options=opts,value=counterpart))],className='ss-filters-row'),html.Div(id='ind-compare-result')]
    elif private:
        children += [html.P('Selecciona M2, M3 o M4 en el motor experimental de similitud.',role='status')]
    else:
        children += [html.Div([field('Jugador de referencia',dcc.Dropdown(id='ind-sim-ref',options=opts,value=selected))],className='ss-filters-row'),
            html.P('M1 · 9 variables de conteos. Misma posición y temporada, mínimo 450 minutos nominales y datos completos.'),
            html.Div(id='ind-sim-result')]
    return html.Div(children,className='ss-analysis')

def format_metric(value, key):
    if value is None: return 'Sin dato'
    if key=='efficiency': return f'{value:.1%}'
    if key=='activity_per100': return f'{value:.2f}'
    return f'{value:,}'

def od003_tables(rows, reference_rows=None):
    from dash import html
    from utils.od003_presentation import metric_groups
    private = all(r.get('schema')=='wyscout-functional-v1' for r in rows)
    groups = [metric_groups(row, minutes_validated=False) for row in rows]
    for row, group in zip(rows, groups):
        group['activity_per100'] = row.get('activity_per100', dict.fromkeys(group['activity']))
    main_key = 'activity_per100' if private else 'activity'
    metrics = ('goals','assists','shots_on_target','passes','interceptions')
    visual = []
    for key in metrics:
        vals = [g[main_key][key] for g in groups]
        comparison_values = vals
        if len(rows)==1 and reference_rows is not None:
            selected=rows[0]
            cohort=[r for r in reference_rows if r.get('position_group')==selected.get('position_group') and r.get('season')==selected.get('season')]
            comparison_values=vals+[(r.get('activity_per100',{}).get(key) if private else r.get(key)) for r in cohort]
        maximum = max((v for v in comparison_values if v is not None),default=0)
        visual.append(html.Div([html.Strong(OD003_LABELS[key]),*[html.Div([
            html.Span(row['player_name'],className='ss-bar-label'),
            html.Div(html.Div(style={'width':f'{100*v/maximum if v is not None and maximum else 0:.2f}%','background':'#e1bd73' if i==0 else '#6ea8d8'},className='ss-metric-fill'),className='ss-metric-track'),
            html.Strong(format_metric(v,main_key))],className='ss-metric-row') for i,(row,v) in enumerate(zip(rows,vals))]],className='ss-metric-group'))
    sections = [panel('Perfil de actividad',[html.P(('Por 100 eventos aceptados. ' if private else 'Conteos ficticios de temporada. ')+('Barras respecto al máximo observado en la misma posición y temporada; no son percentiles.' if len(rows)==1 and reference_rows is not None else 'Escala relativa al mayor valor de los perfiles comparados en cada métrica.')),*visual])]
    for key,title in [('activity','Actividad acumulada'),('efficiency','Ratios de eficiencia')]+([('activity_per100','Actividad por 100 eventos aceptados')] if private else []):
        sections.append(panel(title,[html.Table([
            html.Thead(html.Tr([html.Th('Métrica',scope='col')]+[html.Th(r['player_name'],scope='col') for r in rows])),
            html.Tbody([html.Tr([html.Th(OD003_LABELS[metric],scope='row')]+[html.Td(format_metric(g[key][metric],key)) for g in groups]) for metric in groups[0][key]])],className='ss-analysis-table')]))
    return html.Div(sections)

def profile_card(row):
    from dash import html, dcc
    from urllib.parse import urlencode
    private = row.get('schema')=='wyscout-functional-v1'
    return html.Div([html.H2(row['player_name']),html.P(row['team_name']+' · '+row['league_name']+' · '+row['season']),
        html.Div([kpi(position_label(row),'Posición'),kpi(display(row.get('accepted_events' if private else 'minutes')),'Eventos aceptados' if private else 'Minutos nominales'),
                  kpi(display(row.get('goals')),'Goles'),kpi(display(row.get('assists')),'Asistencias')],className='ss-kpi-grid'),
        html.Div([dcc.Link('Comparar este jugador',href='/comparador?'+urlencode({'record':row['record_id']}),className='ss-cta'),dcc.Link('Buscar similares',href='/similitud?'+urlencode({'record':row['record_id']}),className='ss-cta')],className='ss-context-actions')],className='ss-card')

def register_callbacks(kind, *, row_provider=presentation_rows):
    from dash import callback, Input, Output, html, dcc
    from urllib.parse import urlencode
    if kind=='explorer':
        @callback(Output('ind-results','children'),Input('ind-league','value'),Input('ind-position','value'),Input('ind-search','value'))
        def render(league,position,search):
            rows=filter_rows(row_provider(),league,position,search)
            if not rows: return panel('Explorador',[html.P('No hay jugadores que coincidan con los filtros.')])
            return panel(f'{len(rows):,} registros encontrados',[html.P('Se muestran los primeros 50. Usa los filtros o el nombre para localizar cualquier registro.' if len(rows)>50 else 'Selecciona un jugador para abrir su ficha.'),
                html.Table([html.Thead(html.Tr([html.Th(x,scope='col') for x in ('Jugador','Equipo','Competición','Posición','Goles','Asistencias')])),html.Tbody([
                    html.Tr([html.Td(dcc.Link(r['player_name'],href='/ficha?'+urlencode({'record':r['record_id']}))),html.Td(r['team_name']),html.Td(r['league_name']),html.Td(position_label(r)),html.Td(display(r.get('goals'))),html.Td(display(r.get('assists')))]) for r in rows[:50]])],className='ss-analysis-table')])
    elif kind=='profile':
        @callback(Output('ind-profile-result','children'),Input('ind-profile','value'))
        def render(rid):
            row=select_record(row_provider(),rid)
            if row is None: return panel('Ficha',[html.P('Selecciona un registro válido.')])
            return html.Div([profile_card(row),od003_tables([row],reference_rows=row_provider())])
    elif kind=='compare':
        @callback(Output('ind-compare-result','children'),Input('ind-a','value'),Input('ind-b','value'))
        def render(a,b):
            rows=row_provider()
            x,y=select_record(rows,a),select_record(rows,b)
            if x is None or y is None: return panel('Comparación',[html.P('Selecciona dos registros válidos.')])
            if a == b: return panel('Comparación',[html.P('Selecciona dos registros diferentes.')])
            return html.Div([html.Div([profile_card(x),profile_card(y)],className='ss-comparison-grid'),od003_tables([x,y])])
    elif kind=='similarity':
        @callback(Output('ind-sim-result','children'),Input('ind-sim-ref','value'))
        def render(rid):
            results, features, count = similarity_rows(presentation_rows(), rid)
            labels=', '.join(OD003_LABELS[k] for k in features) or 'ninguna'
            if not results:
                return panel('Sin candidatos válidos',[html.P('Esta referencia no reúne las variables completas, minutos nominales o cohorte posicional requeridos. Selecciona otro perfil.'),html.P(f'Cohorte elegible: {count} · Variables activas: {labels}')])
            return html.Div([html.Div([kpi(len(results),'Candidatos'),kpi(count,'Cohorte elegible'),kpi(len(features),'Variables activas'),kpi(f'{results[0][1]:.1%}','Mejor similitud')],className='ss-kpi-grid'),
                panel('Ranking de perfiles similares',[html.P('Variables: '+labels),html.Table([html.Thead(html.Tr([html.Th(h,scope='col') for h in ('Ranking','Jugador','Equipo','Similitud coseno')])),html.Tbody([
                    html.Tr([html.Td(i),html.Td(dcc.Link(r['player_name'],href='/ficha?'+urlencode({'record':r['record_id']}))),html.Td(r['team_name']),html.Td(html.Div([html.Div(html.Div(style={'width':f'{score*100:.2f}%'},className='ss-metric-fill'),className='ss-metric-track'),html.Strong(f'{score:.2%}')],className='ss-ranked-score'))]) for i,(r,score) in enumerate(results,1)])],className='ss-analysis-table')])])


def load_synthetic_envelope(payload, manifest, trusted_digest, trusted_payload_digest, approved_pins):
    return _load_synthetic_version(payload, manifest, trusted_digest, trusted_payload_digest, approved_pins, 'SSDS-WY-1')


def load_synthetic_diag2_envelope(payload, manifest, trusted_digest, trusted_payload_digest, approved_pins):
    """Explicit DIAG-2 rehearsal; never enables real startup."""
    return _load_synthetic_version(payload, manifest, trusted_digest, trusted_payload_digest, approved_pins, 'SSDS-WY-1-DIAG-2')


def _load_synthetic_version(payload, manifest, trusted_digest, trusted_payload_digest, approved_pins, schema):
    """Contract rehearsal only: in-memory synthetic bytes, no filesystem or real activation.

    Both expected digests must be supplied by the caller independently of the payload.
    This is not a source-rights acceptance mechanism.
    """
    import hashlib
    import json
    import re
    require_safe_mode()
    if not independent_mode():
        raise RuntimeError('Independent fixture mode required')
    def digest_ok(value):
        return isinstance(value, str) and re.fullmatch(r'[0-9a-f]{64}', value) is not None
    if not digest_ok(trusted_digest) or not digest_ok(trusted_payload_digest):
        raise ValueError('Missing trusted digest')
    if type(payload) is not bytes or not 0 < len(payload) <= 32_000_000 or hashlib.sha256(payload).hexdigest() != trusted_payload_digest:
        raise ValueError('Envelope digest mismatch')
    if type(manifest) is not dict or set(manifest) != {'files'} or type(manifest['files']) is not list:
        raise ValueError('Manifest structure')
    if len(manifest['files']) != 5:
        raise ValueError('Manifest coverage')
    stack = [(manifest, 0)]
    budget = 0
    while stack:
        node, depth = stack.pop()
        budget += 1
        if budget > 20000 or depth > 12:
            raise ValueError('Manifest bounds')
        if type(node) is dict:
            if len(node) > 64 or any(type(k) is not str or len(k) > 256 for k in node):
                raise ValueError('Manifest bounds')
            budget += sum(len(k) for k in node)
            stack.extend((v, depth+1) for v in node.values())
        elif type(node) is list:
            if len(node) > 256:
                raise ValueError('Manifest bounds')
            stack.extend((v, depth+1) for v in node)
        elif type(node) is str:
            if len(node) > 8192:
                raise ValueError('Manifest bounds')
            budget += len(node)
        elif node is not None and type(node) not in (int, bool):
            raise ValueError('Manifest value')
        elif type(node) is int and node.bit_length() > 64:
            raise ValueError('Manifest bounds')
        if budget > 20000:
            raise ValueError('Manifest bounds')
    canonical = json.dumps(manifest, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False).encode()
    if hashlib.sha256(canonical).hexdigest() != trusted_digest:
        raise ValueError('Manifest digest mismatch')
    items = set()
    if type(approved_pins) is not dict or set(approved_pins) != {7770599,7770422,7765196,7765310,11743818}:
        raise ValueError('Approved pins required')
    for entry in manifest['files']:
        if type(entry) is not dict or not {'item','version','file_id','name','size','sha256','license','url','doi'} <= set(entry):
            raise ValueError('Manifest entry')
        if type(entry['item']) is not int or entry['item'] in items or entry['license'] != 'CC BY 4.0':
            raise ValueError('Manifest item or rights')
        if any(type(entry[k]) is not int or entry[k] <= 0 for k in ('version','file_id','size')):
            raise ValueError('Manifest pin')
        if not digest_ok(entry['sha256']) or any(type(entry[k]) is not str or not entry[k] for k in ('name','url','doi')) or not entry['url'].startswith('https://'):
            raise ValueError('Manifest metadata')
        if approved_pins[entry['item']] != {k:entry[k] for k in ('version','file_id','name','size','sha256')}:
            raise ValueError('Approved pin mismatch')
        items.add(entry['item'])
    if items != {7770599,7770422,7765196,7765310,11743818}:
        raise ValueError('Manifest coverage')
    def unique_pairs(pairs):
        obj = {}
        for k, v in pairs:
            if k in obj:
                raise ValueError('Duplicate JSON key')
            obj[k] = v
        return obj
    def reject_constant(value):
        raise ValueError('Invalid JSON constant')
    envelope = json.loads(payload, object_pairs_hook=unique_pairs, parse_constant=reject_constant)
    if type(envelope) is not dict or set(envelope) != {'schema','manifest_digest','diagnostics','rows'} or envelope['schema'] != schema or envelope['manifest_digest'] != trusted_digest:
        raise ValueError('Envelope contract')
    diagnostics = envelope['diagnostics']
    counts = ('matches','events','zero_player_events','covered_matches','min_events_per_match','max_events_per_match')
    expected_diagnostics = set(counts + ('event_coverage_policy','minutes_policy'))
    if schema == 'SSDS-WY-1-DIAG-2':
        expected_diagnostics.add('shot_accuracy_mismatches')
    if type(diagnostics) is not dict or set(diagnostics) != expected_diagnostics:
        raise ValueError('Diagnostics contract')
    if any(type(diagnostics[k]) is not int or diagnostics[k] < 0 for k in counts):
        raise ValueError('Diagnostics counts')
    if (diagnostics['event_coverage_policy'] != 'match_presence_only' or diagnostics['minutes_policy'] != 'nominal_90_no_dismissal_adjustment' or
        diagnostics['matches'] <= 0 or diagnostics['min_events_per_match'] <= 0 or
        not diagnostics['matches'] * diagnostics['min_events_per_match'] <= diagnostics['events'] <= diagnostics['matches'] * diagnostics['max_events_per_match'] or
        diagnostics['matches'] != diagnostics['covered_matches'] or diagnostics['zero_player_events'] > diagnostics['events'] or
        diagnostics['min_events_per_match'] > diagnostics['max_events_per_match']):
        raise ValueError('Diagnostics policy')
    n, lo, hi, total = (diagnostics[k] for k in ('matches','min_events_per_match','max_events_per_match','events'))
    if (n == 1 and not lo == hi == total) or (n >= 2 and not (n-1)*lo+hi <= total <= lo+(n-1)*hi):
        raise ValueError('Diagnostics extrema unattainable')
    if type(envelope['rows']) is not list or not 0 < len(envelope['rows']) <= 100_000:
        raise ValueError('Empty or invalid rows')
    for row in envelope['rows']:
        if type(row) is not dict or set(row) != FIELDS:
            raise ValueError('Row structure')
        if any(type(row[k]) is not int or row[k] < 0 for k in METRICS):
            raise ValueError('Noninteger science count')
        if any(type(row[k]) is not int or row[k] <= 0 for k in KEY[2:]):
            raise ValueError('Science identity')
        if row['position_group'] is not None and row['position_group'] not in ('GK','DF','MD','FW'):
            raise ValueError('Science position group')
        if row['age_years'] is not None and (type(row['age_years']) is not int or not 0 <= row['age_years'] <= 100):
            raise ValueError('Science age')
        if row['starts'] > row['appearances'] or row['minutes'] > 90 * row['appearances']:
            raise ValueError('Science participation')
    if schema == 'SSDS-WY-1-DIAG-2':
        mismatch = diagnostics['shot_accuracy_mismatches']
        if type(mismatch) is not int or not 0 <= mismatch <= min(total - diagnostics['zero_player_events'], sum(row['shots'] for row in envelope['rows'])):
            raise ValueError('DIAG-2 mismatch count')
    return validate_rows(envelope['rows'])
