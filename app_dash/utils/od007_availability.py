"""Presentation-only availability contract; no model activation."""
from dash import html

MODELS = {
    "M8": ("Arquetipos", "13 características; DF/MD/FW por separado. Pendientes estabilidad, soporte y validación holdout."),
    "M11": ("Rendimiento futuro", "HOLD: requiere períodos vinculados, exposición positiva y validación cronológica."),
    "M12": ("Valoración relativa", "HOLD: requiere valoraciones EUR fechadas y contexto contractual. Un residual no demuestra infravaloración."),
    "M13": ("Equivalencia entre ligas", "HOLD: requiere transferencias vinculadas, tasas comparables, exposición y validación externa."),
    "M14": ("Recomendación multicriterio", "Descriptivo: requiere criterios validados, pesos explícitos y juicios independientes de relevancia."),
    "M16": ("Adecuación táctica declarada", "Descriptivo: requiere intervalos, tolerancias, unidades verificadas y contexto posicional."),
}

def availability_panel():
    return html.Section([
        html.H2("Modelos experimentales"),
        html.P("Componentes científicos con pruebas sintéticas aceptadas (CP154). Sin validación integrada ni activación con datos reales."),
        html.Ul([
            html.Li([html.Strong(f"{key} — {title}"), html.P(limitation)])
            for key, (title, limitation) in MODELS.items()
        ])
    ], className="ss-card")
