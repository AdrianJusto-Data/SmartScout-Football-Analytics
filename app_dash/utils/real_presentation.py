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
        return fixture_rows()
    if mode == "od003-staging":
        if os.environ.get("SMARTSCOUT_SYNTHETIC_DEMO") == "1":
            raise RuntimeError("OD003 cannot coexist with synthetic mode")
        if path is None or expected_sha256 is None:
            raise ValueError("OD003 path and trusted digest required")
        from utils.od003_local import load_rows
        return prepare_functional_rows(load_rows(path, expected_sha256))
    raise ValueError("Unknown presentation source")

def page_layout(kind, *, staging_rows=None, **query):
    from dash import html, dcc, dash_table
    rows = presentation_rows() if staging_rows is None else staging_rows
    if staging_rows is not None and os.environ.get('SMARTSCOUT_SYNTHETIC_DEMO') == '1':
        raise RuntimeError('Staging rows cannot coexist with synthetic mode')
    opts = options(rows)
    selected = query.get('record')
    if selected is None:
        selected = opts[0]['value'] if opts else None
    elif select_record(rows, selected) is None:
        selected = None
    title = {'home':'SmartScout','explorer':'Explorador','profile':'Ficha jugador','compare':'Comparador','similarity':'Similitud'}[kind]
    children = [html.H1(title,className='ss-title'), html.P('DEMO SINTÉTICA · SSDS-WY-1 · datos ficticios · minutos nominales' if staging_rows is None else 'OD003 · evaluación experimental · actividad por eventos · minutos no validados',className='ss-subtitle')]
    if kind=='home':
        children += [html.Div([html.Div([html.Div(str(v),className='value'),html.Div(k,className='label')],className='ss-kpi') for k,v in [('Registros',len(rows)),('Jugadores',len({r['player_id'] for r in rows})),('Competiciones',len({r['competition_id'] for r in rows}))]],className='ss-kpi-grid'),html.Div([dcc.Link(n,href=p,className='home-card ss-module') for n,p in [('Explorador','/explorador'),('Ficha','/ficha'),('Comparador','/comparador'),('Similitud','/similitud')]],className='ss-module-grid')]
    elif kind=='explorer':
        children += [html.Div([dcc.Input(id='ind-search',type='text',placeholder='Buscar jugador',debounce=True),dcc.Dropdown(id='ind-league',options=sorted({r['league_name'] for r in rows}),placeholder='Competición'),dcc.Dropdown(id='ind-position',options=sorted({r['position_group'] for r in rows if r['position_group']}),placeholder='Posición')],className='ss-filters-row'),html.Div(id='ind-results', role='status', **{'aria-live':'polite'})]
    elif kind=='profile':
        children += [dcc.Dropdown(id='ind-profile',options=opts,value=selected),html.Div(id='ind-profile-result')]
    elif kind=='compare':
        children += [dcc.Dropdown(id='ind-a',options=opts,value=selected),dcc.Dropdown(id='ind-b',options=opts,value=opts[-1]['value'] if opts else None),html.Div(id='ind-compare-result')]
    elif staging_rows is not None:
        children += [html.P('M1 histórico congelado; similitud experimental pendiente de integración.', role='status')]
    else:
        children += [html.P('WY-SIM-1 · similitud descriptiva de conteos de temporada; depende del volumen de juego. No es una predicción ni una métrica por 90 minutos. Misma posición y temporada, mínimo 450 minutos nominales.'),
                     dcc.Dropdown(id='ind-sim-ref',options=opts,value=selected),
                     html.Div(id='ind-sim-result')]
    return html.Div(children)

OD003_LABELS = {
    'goals':'Goles','assists':'Asistencias','shots':'Tiros',
    'shots_on_target':'Tiros a puerta','passes':'Pases',
    'accurate_passes':'Pases precisos','crosses':'Centros',
    'interceptions':'Intercepciones','fouls':'Faltas',
    'yellow_cards':'Tarjetas amarillas','red_cards':'Tarjetas rojas',
    'shot_accuracy':'Precisión de tiro','conversion':'Conversión',
    'pass_accuracy':'Precisión de pase',
}

def od003_tables(rows):
    from dash import html
    from utils.od003_presentation import metric_groups
    groups = [metric_groups(row, minutes_validated=False) for row in rows]
    for row, group in zip(rows, groups):
        group['activity_per100'] = row.get('activity_per100', dict.fromkeys(group['activity']))
    sections = []
    for key, title in (('activity','Actividad acumulada'),('efficiency','Eficiencia'),('activity_per100','Estilo de actividad por 100 eventos aceptados'),('per90','Productividad por 90 minutos')):
        def format_value(value):
            if value is None:
                return 'Sin dato'
            return f'{value:.1%}' if key == 'efficiency' else (f'{value:.2f}' if key == 'activity_per100' else str(value))
        sections.append(html.Div([html.H3(title),html.Table([
            html.Tr([html.Th('Métrica', scope='col')]+[html.Th(r['player_name']+' · '+r['team_name'], scope='col') for r in rows])
        ]+[html.Tr([html.Th(OD003_LABELS[metric]+(' /90' if key == 'per90' else ''), scope='row')]+[html.Td(format_value(g[key][metric])) for g in groups])
           for metric in groups[0][key]])]))
    return html.Div([html.P('Minutos no validados: productividad temporal no disponible.'),html.P('Las tasas por 100 eventos describen estilo de actividad, no rendimiento por tiempo.')]+sections)

def register_callbacks(kind, *, row_provider=presentation_rows):
    from dash import callback, Input, Output, html, dcc
    from urllib.parse import urlencode
    if kind=='explorer':
        @callback(Output('ind-results','children'),Input('ind-league','value'),Input('ind-position','value'),Input('ind-search','value'))
        def render(league,position,search):
            rows=filter_rows(row_provider(),league,position,search)
            return html.Div([html.P(str(len(rows))+' registros' if rows else 'No hay jugadores que coincidan con los filtros.')]+[html.Div([dcc.Link(r['player_name'],href='/ficha?'+urlencode({'record':r['record_id']})),html.Span(' · '+r['team_name']+' · '+r['league_name']+' · '+('Minutos no validados' if r.get('minutes') is None else str(r['minutes'])+' min nominales'))],className='ss-card') for r in rows])
    elif kind=='profile':
        @callback(Output('ind-profile-result','children'),Input('ind-profile','value'))
        def render(rid):
            row=select_record(row_provider(),rid)
            if row is None: return html.P('Registro no disponible')
            return html.Div([html.H2(row['player_name']),html.P(row['team_name']+' · '+row['league_name']),html.P('Eventos aceptados: '+display(row.get('accepted_events'))),html.Table([html.Tr([html.Th({'age_years':'Edad','position_group':'Posición'}[k], scope='row'),html.Td(display(row.get(k)))]) for k in ('age_years','position_group')]),od003_tables([row])])
    elif kind=='compare':
        @callback(Output('ind-compare-result','children'),Input('ind-a','value'),Input('ind-b','value'))
        def render(a,b):
            rows=row_provider()
            x,y=select_record(rows,a),select_record(rows,b)
            if x is None or y is None: return html.P('Selecciona dos registros válidos', role='status')
            if a == b: return html.P('Selecciona dos registros diferentes', role='status')
            return od003_tables([x,y])

    elif kind=='similarity':
        @callback(Output('ind-sim-result','children'),Input('ind-sim-ref','value'))
        def render(rid):
            results, features, count = similarity_rows(presentation_rows(), rid)
            return html.Div([
                html.P(f'Cohorte elegible (incluye referencia): {count} · Variables activas: '+(', '.join(features) or 'ninguna')),
                html.P('Sin candidatos válidos' if not results else f'{len(results)} candidatos'),
                html.Table([html.Tr([html.Th('Jugador'),html.Th('Equipo'),html.Th('Coseno')])]+[
                    html.Tr([html.Td(dcc.Link(r['player_name'],href='/ficha?'+urlencode({'record':r['record_id']}))),html.Td(r['team_name']),html.Td(f'{score:.4f}')]) for r,score in results])])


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
