"""Synthetic V2 page; never register when disabled."""
import os
from dash import html, dcc, Input, Output, State, callback, register_page, ctx, no_update
from smartscout_data.integration.scouting_v2 import enabled, options, rank
from utils.scouting_v2_view import LABELS, REASONS, percent, view, weight_total

FLAGS = (os.environ.get("SMARTSCOUT_SYNTHETIC_DEMO"), os.environ.get("SMARTSCOUT_DASH_NEXT"))
ACTIVE = enabled(*FLAGS)

PANEL = {"padding":"20px","border":"1px solid #8794a5","borderRadius":"12px","minWidth":0}
GRID = {"display":"grid","gridTemplateColumns":"repeat(auto-fit,minmax(min(100%,300px),1fr))","gap":"18px"}
GOLD = "#b58a43"
def control(key, label, value, maximum, step):
    return html.Div([
        html.Label(label, htmlFor="dn-"+key, style={"fontWeight":600}),
        dcc.Slider(0,maximum,step,value=value,id="dn-slider-"+key,marks={0:"0",maximum:str(maximum)},tooltip={"placement":"bottom"}),
        dcc.Input(id="dn-"+key,type="number",min=0,max=maximum if key!="budget" else None,step="any",value=value,style={"width":"120px"})
    ],style={"marginBottom":"14px"})

def methodology_guide():
    descriptions = [
        ("Encaje deportivo", "Adecuación al rol solicitado. En un modelo real podría basarse en similitud con perfiles de referencia y métricas específicas del rol."),
        ("Rendimiento", "Desempeño actual. Podría basarse en indicadores por 90 minutos y comparaciones con jugadores de posición equivalente."),
        ("Potencial", "Margen de desarrollo futuro. Podría considerar edad, trayectoria y evolución del rendimiento."),
        ("Oportunidad", "Atractivo de la operación. Podría considerar coste, rendimiento relativo y condiciones de contratación."),
        ("Confianza", "Solidez de la información. Podría considerar minutos observados, cobertura y calidad de datos.")
    ]
    return html.Aside([
        html.H3("03 · Guía metodológica"),
        html.P("Las cinco dimensiones actuales son entradas ficticias del fixture, entre 0 y 1. No se estiman a partir de jugadores reales."),
        *[html.Details([html.Summary(html.Strong(name)),html.P(description)],open=True,style={"marginBottom":"12px"}) for name,description in descriptions],
        html.H4("¿Cómo se calcula el ranking?"),
        html.P("El adaptador suma cada dimensión multiplicada por su peso. La interfaz muestra el resultado sobre 100."),
        html.P("Ejemplo: una dimensión de 80/100 con peso del 20% aporta 16 puntos."),
        html.Small("Las bases de cálculo real descritas son posibilidades conceptuales, no fórmulas científicas aprobadas. Confianza no equivale a probabilidad calibrada.")
    ],style={**PANEL,"fontSize":"14px","lineHeight":"1.5"})

def methodology_table():
    rows = [
        ("Encaje deportivo","Adecuación al rol solicitado","Similitud con perfiles de referencia y métricas específicas del rol"),
        ("Rendimiento","Calidad deportiva actual","Estadísticas por 90 minutos y comparación posicional"),
        ("Potencial","Capacidad de desarrollo futuro","Edad, trayectoria y evolución del rendimiento"),
        ("Oportunidad","Atractivo de la contratación","Coste, rendimiento relativo y condiciones económicas"),
        ("Confianza","Solidez de la información","Minutos observados, cobertura y calidad de datos")
    ]
    return html.Details([
        html.Summary(html.Strong("Metodología · Qué evalúa cada dimensión")),
        html.P("Bases de cálculo real propuestas; actualmente se utilizan entradas sintéticas suministradas al adaptador."),
        html.Div(html.Table([
            html.Thead(html.Tr([html.Th(x,style={"padding":"12px","textAlign":"left","background":"#14263e","color":"white"}) for x in ("Dimensión","Qué evalúa","Posible base de cálculo real")])),
            html.Tbody([html.Tr([html.Td(x,style={"padding":"12px","borderBottom":"1px solid #8794a5"}) for x in row]) for row in rows])
        ],style={"width":"100%","borderCollapse":"collapse"}),style={"overflowX":"auto"}),
        html.H4("Ejemplo visual · cinco pesos del 20 %"),
        *[html.Div([html.Div(f"{name}: {value}/100 × 20% = {value/5:g} puntos"),bar(value/100)]) for name,value in zip(LABELS.values(),[90,80,85,65,90])],
        html.H3("Puntuación ilustrativa: 82/100"),
        html.Small("Ejemplo fijo, no resultado de una evaluación. Las fórmulas reales de las dimensiones no están validadas.")
    ],open=True,style={**PANEL,"marginTop":"18px"})

def layout(**kwargs):
    if not ACTIVE:
        return html.Div("No disponible")
    from utils.od008_synthetic_ui import synthetic_panels
    from utils.od003_similarity import synthetic_od003_rows
    from utils.od003_similarity_ui import layout as similarity_layout
    opts=options()
    default_role=next(iter(opts["roles"]))
    return html.Div([
        html.Div([html.H1("Centro de decisión deportiva"),html.P("Scouting V2 · DEMO SINTÉTICA — puntuaciones ilustrativas, no predicciones reales")],style={"background":"#14263e","color":"#fff","padding":"22px","borderRadius":"12px","marginBottom":"18px"}),
        html.Div([html.Div([html.Div(value,className="value"),html.Div(label,className="label")],className="ss-kpi") for value,label in [("3.071.395","Eventos procesados · estudio histórico"),("2.690","Perfiles derivados · estudio histórico"),("5.645","Comparaciones verificadas"),("M2–M4","Modelos ejecutables en esta demo")]],className="ss-kpi-grid"),
        similarity_layout(synthetic_od003_rows(),synthetic=True),
        html.H2("Estrategia de contratación · perfiles ficticios"),
        html.Div([
            html.Div([html.H3("01 · Necesidad deportiva"),html.Label("Escenario"),
                dcc.Dropdown([{"label":"Perfiles ficticios","value":"fictional"},{"label":"Sin perfiles","value":"empty"}],"fictional",id="dn-scenario",clearable=False),
                html.Label("Rol"),dcc.Dropdown([{"label":k.replace("_"," "), "value":k} for k in opts["roles"]],value=default_role,id="dn-role"),
                control("budget","Presupuesto máximo (M€)",1,50,0.5), html.Small("La barra cubre 0–50 M€. Para cantidades superiores utiliza la entrada precisa.")],style=PANEL),
            html.Div([html.H3("02 · Estrategia de contratación"),
                *[control("weight-"+k,LABELS[k]+" (%)",opts["preset"][k]*100,100,1) for k in LABELS],
                html.Div(id="dn-total",role="status"),html.Button("Restablecer preset ilustrativo",id="dn-reset",n_clicks=0,style={"background":"#14263e","color":"#fff","border":"1px solid #b58a43","padding":"8px 12px","borderRadius":"6px"})],style=PANEL),
            methodology_guide()
        ],style={**GRID,"gridTemplateColumns":"repeat(auto-fit,minmax(min(100%,260px),1fr))","alignItems":"start"}),
        html.Button("Evaluar candidatos",id="dn-apply",n_clicks=0,style={"background":GOLD,"color":"#14263e","fontWeight":700,"padding":"12px 24px","border":0,"borderRadius":"8px","margin":"18px 0"}),
        html.P("Los resultados se eliminan al cambiar la configuración. Pulsa Evaluar candidatos para actualizar."),
        html.Div(evaluate(0,"fictional",default_role,1,*[opts["preset"][k]*100 for k in LABELS]),id="dn-results",role="status"), methodology_table(), synthetic_panels()
    ],style={"fontSize":"16px","width":"100%","maxWidth":"none","margin":"auto"})

def bar(value):
    return html.Div(html.Div(style={"width":f"{value*100}%","height":"9px","background":GOLD,"borderRadius":"6px"}),style={"background":"#8794a5","height":"9px","borderRadius":"6px","margin":"8px 0"})

def render(response):
    eligible,excluded=view(response)
    result=response["result"]
    groups={}
    for row in excluded:
        groups.setdefault(row["reason"],[]).append(row["player_id"])
    return html.Div([
        html.H2("04 · Ranking de candidatos"),
        html.P(f"Rol: {result['role'].replace('_',' ')} | Presupuesto: {result['budget_eur']:,} € | Escenario: {response['scenario']}"),
        html.Details([html.Summary("Procedencia sintética"),html.Small(response["fixture_digest"])]),
        html.Div([html.Div([html.Small(label),html.H2(value)],style=PANEL) for label,value in [("Elegibles",len(eligible)),("Excluidos",len(excluded)),("Mejor puntuación",percent(eligible[0]["score"]) if eligible else "—")]],style=GRID),
        html.P("Sin candidatos elegibles") if not eligible else None,
        *[html.Div([html.H3(f"{i+1}. {row['player_id']} — {percent(row['score'])}/100"),bar(row["score"]),
            html.P(f"Valor: {row['value_eur']:,} € | Cobertura: {percent(row['coverage'])}%"),
            html.P("Ausentes: "+(", ".join(LABELS[k] for k in row["missing"]) or "Ninguna")),
            html.Details([html.Summary("Desglose de contribuciones"),
                *[html.Div([html.Strong(LABELS[k]),html.P(f"Entrada: {percent(row['inputs'][k])} | Peso: {percent(row['weights'][k])}% | Aportación: {percent(row['contributions'][k])} pts"),bar(row["contributions"][k]) if row["contributions"][k] is not None else None]) for k in LABELS]],open=i==0)
        ],style={**PANEL,"marginTop":"12px"}) for i,row in enumerate(eligible)],
        html.H3("Exclusiones"),
        *[html.Details([html.Summary(f"{REASONS[k]} ({len(ids)})"),html.Ul([html.Li(x) for x in ids])]) for k,ids in groups.items()]
    ])

def evaluate(n, scenario, role, budget, *values):
    if not ACTIVE:
        return html.Div("No disponible")
    try:
        if not weight_total(values)[1]:
            raise ValueError("Pesos inválidos")
        response = rank(scenario=scenario, role=role, budget_meur=budget,
                        weights=dict(zip(LABELS,(v/100 for v in values))),
                        synthetic=FLAGS[0], next_flag=FLAGS[1])
    except ValueError:
        return html.Div("Solicitud inválida: revisa rol, presupuesto y pesos (100 %).", role="alert")
    return render(response)

def dispatch_evaluation(n, scenario, role, budget, *values):
    if ctx.triggered_id != "dn-apply":
        return html.P("Configuración modificada. Evalúa de nuevo.", role="status")
    return evaluate(n, scenario, role, budget, *values)

if ACTIVE:
    from utils.od003_similarity import synthetic_od003_rows, rank_synthetic_records
    from utils.od003_similarity_ui import register as register_similarity
    register_similarity(synthetic_od003_rows,ranker=rank_synthetic_records,synthetic=True)
    register_page(__name__, path="/scouting-v2", name="Scouting V2")
    callback(Output("dn-results","children"), Input("dn-apply","n_clicks"),
             Input("dn-scenario","value"), Input("dn-role","value"), Input("dn-budget","value"),
             *[Input("dn-weight-"+k,"value") for k in LABELS], prevent_initial_call=True)(dispatch_evaluation)

    @callback(Output("dn-total","children"),Output("dn-apply","disabled"),*[Input("dn-weight-"+k,"value") for k in LABELS])
    def live_total(*values):
        total,valid=weight_total(values)
        return ("Pesos: inválidos" if total is None else f"Pesos: {total:.8g}% — "+("válidos" if valid else "deben sumar 100%")),not valid

    def bind_control(key,maximum,reset_value=None):
        inputs=[Input("dn-slider-"+key,"value"),Input("dn-"+key,"value")]
        if reset_value is not None:
            inputs.append(Input("dn-reset","n_clicks"))
        @callback(Output("dn-slider-"+key,"value"),Output("dn-"+key,"value"),*inputs,prevent_initial_call=True)
        def sync(slider,number,*reset):
            if ctx.triggered_id=="dn-reset":
                return reset_value,reset_value
            if ctx.triggered_id=="dn-slider-"+key:
                return no_update,slider
            if type(number) in (int,float) and 0<=number<=maximum:
                return number,no_update
            if key=="budget" and type(number) in (int,float) and number>maximum:
                return maximum,no_update
            return no_update,no_update
    bind_control("budget",50)
    for key,value in options()["preset"].items():
        bind_control("weight-"+key,100,value*100)
