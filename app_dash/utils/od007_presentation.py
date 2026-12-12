"""Opt-in presentation for scientific candidates; no real-data activation."""
from dash import html

TITLES = {"M14": "Recomendación multicriterio", "M16": "Adecuación a requisitos declarados"}

def ranking_panel(model, result=None, labels=None, *, allowed_ids=None):
    """Render the scientific contract without recalculating or imputing scores."""
    if model not in TITLES:
        raise ValueError("Unsupported model")
    labels = labels or {}
    children = [
        html.H2(TITLES[model]),
        html.P("Experimental · puntuación descriptiva, no probabilidad predictiva."),
    ]
    if result is None:
        children.append(html.P("Sin resultados disponibles.", role="status"))
    else:
        ranked = result["ranked"]
        excluded = result["excluded"]
        # Real consumers must supply the independently validated positional cohort.
        if allowed_ids is not None:
            identities = [row["id"] for row in ranked + excluded]
            if len(set(identities)) != len(identities) or not set(identities).issubset(set(allowed_ids)):
                raise ValueError("Invalid or cross-cohort ranking identity")
        children.append(html.P(f"Candidatos: {len(ranked)} · Excluidos: {len(excluded)}", role="status"))
        children.append(html.Table([
            html.Caption("Ranking y contribuciones ponderadas"),
            html.Thead(html.Tr([html.Th(x, scope="col") for x in ("Posición", "Perfil", "Puntuación", "Contribuciones")])),
            html.Tbody([
                html.Tr([html.Td(i), html.Td(labels.get(row["id"], row["id"])),
                         html.Td(f'{row["score"]:.2%}'),
                         html.Td(html.Ul([html.Li(f"{key}: {value:.2%}") for key, value in sorted(row["contributions"].items())]))])
                for i, row in enumerate(ranked, 1)
            ])
        ]))
        if not ranked:
            children.append(html.P("No hay candidatos elegibles."))
        if excluded:
            children.extend([html.H3("Exclusiones"), html.Ul([
                html.Li(f'{labels.get(row["id"], row["id"])}: faltan {", ".join(row["missing"])}')
                for row in excluded
            ])])
    return html.Section(children, className="ss-card")
