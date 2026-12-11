"""Evaluation-only OD003 controls; no production activation."""
from dash import html, dcc, callback, Input, Output
from urllib.parse import urlencode
from utils.od003_similarity import FEATURES, rank_records

def layout(rows):
    opts = [{"label": r["player_name"]+" · "+r["team_name"], "value": r["record_id"]}
            for r in rows if r["position_group"] in ("DF","MD","FW") and r["accepted_events"] >= 250 and r["shots"] and r["passes"]]
    return html.Div([
        html.P("Evaluación experimental OD003. M1 histórico no sustituido. M2 global; M3 posicional experimental; M4 posicional configurable. Cohorte de entrenamiento: Italia, Francia y Alemania."),
        html.Label("Modelo", htmlFor="od3-model"),
        dcc.Dropdown(id="od3-model", options=["M2","M3","M4"], value="M2", clearable=False),
        html.Label("Jugador de referencia", htmlFor="od3-ref"),
        dcc.Dropdown(id="od3-ref", options=opts, value=opts[0]["value"] if opts else None),
        html.Div([html.P("Pesos relativos M4 (mínimo tres variables activas).")]+[
            html.Div([html.Label(f, htmlFor="od3-w-"+f), dcc.Input(id="od3-w-"+f,type="number",min=0,max=100,value=1)]) for f in FEATURES],id="od3-weights",style={"display":"none"}),
        html.Div(id="od3-results",role="status", **{"aria-live":"polite"})
    ])

def register(row_provider):
    @callback(Output("od3-weights","style"),Input("od3-model","value"))
    def controls(model):
        return {} if model=="M4" else {"display":"none"}

    @callback(Output("od3-results","children"),Input("od3-ref","value"),Input("od3-model","value"),
              *[Input("od3-w-"+f,"value") for f in FEATURES])
    def render(reference,model,*weights):
        if not reference:
            return html.P("Selecciona una referencia elegible.")
        try:
            if model=="M4" and any(type(w) not in (int,float) or not 0<=w<=100 for w in weights):
                raise ValueError("Invalid weights")
            results=rank_records(row_provider(),reference,model,weights if model=="M4" else None)
        except (ValueError,TypeError,StopIteration):
            return html.P("Referencia o configuración no válida.")
        if not results:
            return html.P("Sin candidatos válidos.")
        return html.Table([html.Tr([html.Th(x,scope="col") for x in ("Jugador","Equipo","Coseno")])]+[
            html.Tr([html.Td(dcc.Link(r["player_name"],href="/ficha?"+urlencode({"record":r["record_id"]}))),
                      html.Td(r["team_name"]),html.Td(f"{score:.2%}")]) for r,score in results])
