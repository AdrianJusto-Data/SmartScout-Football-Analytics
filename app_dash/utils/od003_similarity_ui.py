"""Shared presentation of the existing OD003 M2/M3/M4 ranking engine."""
from dash import html, dcc, callback, Input, Output
from urllib.parse import urlencode
from utils.od003_similarity import FEATURES, rank_records
from utils.real_presentation import kpi, panel, field, POSITION_LABELS

LABELS=dict(zip(FEATURES,("Goles","Asistencias","Tiros","Tiros a puerta","Pases","Pases precisos","Centros","Intercepciones","Faltas","Tarjetas","Precisión de tiro","Conversión","Precisión de pase")))
MODEL_LABELS={"M2":"M2 · Coseno global","M3":"M3 · Cohorte posicional","M4":"M4 · Pesos configurables"}
MODEL_DESCRIPTIONS={"M2":"Normalización global a partir de la cohorte de entrenamiento.","M3":"Compara la misma familia posicional y aplica ponderación experimental por redundancia.","M4":"La misma familia posicional, con pesos relativos editables de las 13 variables."}

def layout(rows, *, synthetic=False, reference=None):
    eligible=[r for r in rows if r["position_group"] in ("DF","MD","FW") and r["accepted_events"] >= 250 and r["shots"] and r["passes"]]
    opts=[{"label":r["player_name"]+" · "+r["team_name"],"value":r["record_id"]} for r in eligible]
    default=next((r["record_id"] for r in eligible if r["competition_id"] in (364,795)),opts[0]["value"] if opts else None)
    if reference in {o["value"] for o in opts}:
        default=reference
    return html.Div([
        html.H2("Laboratorio de similitud M2–M4"),
        html.P("60 perfiles completamente ficticios; entrenamiento y holdout ilustrativos. Se ejecuta el mismo motor numérico de la evaluación histórica." if synthetic else "Evaluación histórica privada. Entrenamiento: Italia, Francia y Alemania; Inglaterra y España como holdout."),
        html.Div([field("Modelo",dcc.Dropdown(id="od3-model",options=[{"label":v,"value":k} for k,v in MODEL_LABELS.items()],value="M2",clearable=False)),
                  field("Jugador de referencia",dcc.Dropdown(id="od3-ref",options=opts,value=default,clearable=False))],className="ss-filters-row"),
        html.Div([html.P("Pesos relativos M4 (mínimo tres variables activas). Los conteos se expresan por 100 eventos aceptados.")]+[
            html.Div([html.Label(LABELS[f],htmlFor="od3-w-"+f),dcc.Input(id="od3-w-"+f,type="number",min=0,max=100,value=1,debounce=True)]) for f in FEATURES],id="od3-weights",className="ss-weight-grid",style={"display":"none"}),
        html.Div(id="od3-results",role="status", **{"aria-live":"polite"})
    ],className="ss-card")

def render_ranking(row_provider, ranker, reference, model, weights, *, synthetic=False):
    if not reference: return html.P("Selecciona una referencia elegible.")
    try:
        if model=="M4" and any(type(w) not in (int,float) or not 0<=w<=100 for w in weights):
            raise ValueError("Invalid weights")
        results=ranker(row_provider(),reference,model,weights if model=="M4" else None)
    except (ValueError,TypeError,StopIteration):
        return html.P("Referencia o configuración no válida. Comprueba que al menos tres variables tienen peso y que la referencia es elegible.",role="status")
    if not results: return html.P("Sin candidatos válidos para esta referencia. Selecciona otra.")
    return html.Div([html.P(MODEL_DESCRIPTIONS[model]),html.Div([kpi(model,"Modelo"),kpi(len(results),"Candidatos"),kpi("13","Variables de entrada"),kpi(f"{results[0][1]:.1%}","Mejor similitud")],className="ss-kpi-grid"),
        html.Table([html.Thead(html.Tr([html.Th(x,scope="col") for x in ("Ranking","Jugador","Equipo","Posición","Coseno")])),html.Tbody([
            html.Tr([html.Td(i),html.Td(r["player_name"] if synthetic else dcc.Link(r["player_name"],href="/ficha?"+urlencode({"record":r["record_id"]}))),html.Td(r["team_name"]),html.Td(POSITION_LABELS.get(r["position_group"],r["position_group"])),html.Td(html.Div([html.Div(html.Div(style={"width":f"{score*100:.2f}%"},className="ss-metric-fill"),className="ss-metric-track"),html.Strong(f"{score:.2%}")],className="ss-ranked-score"))]) for i,(r,score) in enumerate(results,1)])],className="ss-analysis-table"),
        html.P("Similitud descriptiva; no es probabilidad de éxito de fichaje.",className="ss-disclosure")])

def register(row_provider, *, ranker=rank_records, synthetic=False):
    @callback(Output("od3-weights","style"),Input("od3-model","value"))
    def controls(model):
        return {} if model=="M4" else {"display":"none"}

    @callback(Output("od3-results","children"),Input("od3-ref","value"),Input("od3-model","value"),
              *[Input("od3-w-"+f,"value") for f in FEATURES])
    def render(reference,model,*weights):
        return render_ranking(row_provider,ranker,reference,model,weights,synthetic=synthetic)
