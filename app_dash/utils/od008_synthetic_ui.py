"""Synthetic-only OD008 demonstrations; no access to real data or loaders."""
from dash import html
from utils.od007_availability import availability_panel
from utils.od007_presentation import ranking_panel
from smartscout_data.science.archetypes_m8 import fit_archetypes, assign
from smartscout_data.science.hybrid_m14 import recommend
from smartscout_data.science.tactical_m16 import tactical_fit

def synthetic_panels():
    ids = ("FICTICIO-A", "FICTICIO-B", "FICTICIO-C")
    train = [[base + j * 0.01 for j in range(13)] for base in (0.1, 0.12, 0.8, 0.82)]
    profiles = [[base + j * 0.01 for j in range(13)] for base in (0.11, 0.81, 0.15)]
    clusters = assign(fit_archetypes(train, k=2), profiles)
    fit = tactical_fit([
        {"id": key, "features": {"indicador_ficticio": value}}
        for key, value in zip(ids, (0.8, 0.5, None))
    ], {"indicador_ficticio": (0.7, 0.9, 0.4, 1.0)})
    fit_scores = {row["id"]: row["score"] for row in fit["ranked"]}
    combined = recommend([
        {"id": key, "scores": {"similitud_ficticia": similarity,
                                "adecuacion_declarada": fit_scores.get(key)}}
        for key, similarity in zip(ids, (0.7, 0.9, 0.8))
    ], {"similitud_ficticia": 0.5, "adecuacion_declarada": 0.5})
    return html.Div([
        availability_panel(),
        html.H2("Demostración OD008 · exclusivamente sintética"),
        html.P("Perfiles y entradas inventados de una sola cohorte ficticia. No son resultados de jugadores reales ni validación empírica."),
        html.Section([html.H3("M8 — Agrupación exploratoria"),
            html.P("13 dimensiones ficticias, cuatro perfiles de entrenamiento y dos grupos. Identificadores de grupo arbitrarios; sin etiquetas tácticas ni evidencia de estabilidad."),
            html.Ul([html.Li(f"{key}: grupo {int(group)+1}") for key, group in zip(ids, clusters)])
        ], className="ss-card"),
        html.P("M16: indicador ficticio adimensional, intervalo 0,7–0,9, tolerancia 0,4. M14: pesos iguales de similitud ficticia y adecuación declarada."),
        ranking_panel("M16", fit, allowed_ids=ids),
        ranking_panel("M14", combined, allowed_ids=ids),
    ])
