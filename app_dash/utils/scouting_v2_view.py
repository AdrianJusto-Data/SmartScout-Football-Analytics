"""Presentation only: preserve adapter order and values."""
LABELS = dict(fit="Encaje deportivo", performance="Rendimiento", potential="Potencial", opportunity="Oportunidad", confidence="Confianza")
REASONS = dict(family_mismatch="Familia incompatible", missing_or_invalid_value="Valor no disponible", over_budget="Supera presupuesto", missing_weighted_dimension="Dimensión ponderada ausente")

def percent(value):
    return "Sin dato" if value is None else f"{value * 100:.2f}"

def view(response):
    result = response["result"]
    return result["eligible"], result["excluded"]

def weight_total(values):
    from math import isfinite, fsum
    if len(values) != 5 or any(type(x) not in (int,float) or not isfinite(x) or not 0 <= x <= 100 for x in values):
        return None, False
    total = fsum(values)
    return total, abs(total - 100) <= 1e-7
