"""Opt-in synthetic scientific preview; real activation remains HOLD."""
from dash import html, dcc, Input, Output, callback
from utils.expansion_preview import preview_rows, calculate

FEATURES = (
    ("goals_per90", "Goles / 90"), ("assists_per90", "Asistencias / 90"),
    ("shots_per90", "Tiros / 90"), ("shots_on_target_per90", "Tiros a puerta / 90"),
    ("passes_per90", "Pases / 90"), ("accurate_passes_per90", "Pases precisos / 90"),
    ("crosses_per90", "Centros / 90"), ("interceptions_per90", "Intercepciones / 90"),
    ("fouls_per90", "Faltas / 90"), ("cards_per90", "Tarjetas / 90"),
    ("shot_accuracy", "Precisión de tiro"), ("conversion", "Conversión"),
    ("pass_accuracy", "Precisión de pase"),
)
def layout():
    rows = preview_rows()
    return html.Div([
        html.H2("Modelos ampliados — demo sintética"),
        html.P("Perfiles ficticios independientes de M1. No son resultados reales."),
        dcc.Dropdown(id="exp-model", clearable=False, options=[
            {"label":"M1 original","value":"M1"}, {"label":"M2 ampliado — global","value":"M2"},
            {"label":"M3 posicional","value":"M3"}, {"label":"M4 personalizado — configurable global","value":"M4"}], value="M1"),
        dcc.Dropdown(id="exp-ref", options=[{"label":r["player_name"],"value":str(r["player_id"])} for r in rows if r["position_group"]!="GK"], value="1", clearable=False),
        html.P("M3: pesos iguales de demostración, no calibrados. M4: pesos configurables."),
        html.Div([html.Div([html.Label(label, htmlFor="exp-w-"+key),
            dcc.Input(id="exp-w-"+key,type="number",min=0,max=100,step=1,value=1)]) for key,label in FEATURES],id="exp-controls"),
        html.Div(id="exp-summary",role="status")
    ],className="ss-card")

def register_callbacks():
    @callback(Output("exp-controls","style"),Input("exp-model","value"))
    def controls(model):
        return {} if model=="M4" else {"display":"none"}

    @callback(Output("exp-summary","children"),Input("exp-model","value"),Input("exp-ref","value"),
              [Input("exp-w-"+key,"value") for key,_ in FEATURES])
    def render(model, reference, *weights):
        if model=="M1":
            return "M1 disponible en el panel original."
        try:
            result=calculate(model,reference,weights)
        except (ValueError,TypeError):
            return "Configuración inválida o referencia no disponible."
        return html.Div([html.P(f'{result["status"]} · Cohorte: {result["cohort"]} · Excluidos por ausencia: {result["missing_excluded"]}'),
            html.P("Características activas: "+", ".join(result["active_features"])),
            html.Ol([html.Li(f"Perfil ficticio {key[-1]} — {score:.2%}") for key,score in result["results"]])])
