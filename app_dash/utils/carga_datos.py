"""Carga de datos con cache para Dash."""
from functools import lru_cache, wraps
from utils.real_presentation import independent_mode, require_safe_mode

def guarded_cache(func):
    cached = lru_cache(maxsize=1)(func)
    @wraps(func)
    def guarded(*args, **kwargs):
        require_safe_mode()
        if independent_mode():
            raise RuntimeError('Legacy loader disabled in independent mode')
        return cached(*args, **kwargs)
    guarded.cache_clear = cached.cache_clear
    return guarded
import os
from pathlib import Path
import pandas as pd

RUTA_BASE = Path(__file__).resolve().parents[2]
RUTA_GOLD = RUTA_BASE / 'data' / 'gold'
RUTA_SILVER = RUTA_BASE / 'data' / 'silver'
RUTA_REPORTS = RUTA_BASE / 'reports'


@guarded_cache
def cargar_final() -> pd.DataFrame:
    if os.environ.get('SMARTSCOUT_SYNTHETIC_DEMO') == '1':
        from utils.presentation_fixture import synthetic_players
        return synthetic_players()
    ruta = RUTA_GOLD / 'scouting_dataset_FINAL.parquet'
    if ruta.exists():
        return pd.read_parquet(ruta)
    ruta = RUTA_GOLD / 'scouting_dataset_FINAL.csv'
    return pd.read_csv(ruta, low_memory=False)


@guarded_cache
def cargar_final_preparado() -> pd.DataFrame:
    """Dataset FINAL con features imputadas y `_pn` listo para KNN."""
    from utils.similitud import preparar_features, normalizar_nombre
    df = cargar_final().copy()
    df = df[df['Primary_Position'] != 'GK'].copy()
    df = preparar_features(df)
    df['_pn'] = df['Player'].apply(normalizar_nombre)
    return df


@guarded_cache
def cargar_top_promesas() -> pd.DataFrame:
    if os.environ.get('SMARTSCOUT_SYNTHETIC_DEMO') == '1':
        return cargar_final().copy()
    ruta = RUTA_GOLD / 'top_promesas.csv'
    return pd.read_csv(ruta) if ruta.exists() else pd.DataFrame()


@guarded_cache
def cargar_validacion() -> pd.DataFrame:
    if os.environ.get('SMARTSCOUT_SYNTHETIC_DEMO') == '1':
        return pd.DataFrame()
    ruta = RUTA_REPORTS / 'validacion_cruzada_por_jugador.csv'
    return pd.read_csv(ruta) if ruta.exists() else pd.DataFrame()


def cargar_recomendaciones(nombre_fichero: str) -> pd.DataFrame:
    require_safe_mode()
    if independent_mode():
        raise RuntimeError('Legacy loader disabled')
    if os.environ.get('SMARTSCOUT_SYNTHETIC_DEMO') == '1':
        return pd.DataFrame()
    ruta = RUTA_REPORTS / nombre_fichero
    return pd.read_csv(ruta) if ruta.exists() else pd.DataFrame()


def listar_recomendaciones() -> list:
    require_safe_mode()
    if independent_mode():
        raise RuntimeError('Legacy loader disabled')
    if os.environ.get('SMARTSCOUT_SYNTHETIC_DEMO') == '1':
        return []
    return sorted(p.name for p in RUTA_REPORTS.glob('recomendaciones_*.csv'))


# ─── Utilidades de presentación ────────────────────────────────
TOP_LEAGUES = {
    'Premier League (Inglaterra)',
    'La Liga (España)',
    'Serie A (Italia)',
    'Bundesliga (Alemania)',
    'Ligue 1 (Francia)',
}

def league_emoji(liga) -> str:
    if not liga:
        return '—'
    return ('🟢 ' if liga in TOP_LEAGUES else '⚪ ') + liga

def normalize_similarity(sims) -> list:
    import numpy as np
    arr = np.asarray(sims, dtype=float)
    if not arr.size:
        return []
    lo, hi = float(arr.min()), float(arr.max())
    if hi - lo < 1e-9:
        return [50.0] * len(arr)
    return [round((v - lo) / (hi - lo) * 100, 1) for v in arr]

@guarded_cache
def cargar_predicciones_valor() -> pd.DataFrame:
    if os.environ.get('SMARTSCOUT_SYNTHETIC_DEMO') == '1':
        return pd.DataFrame()
    ruta = RUTA_GOLD / 'predicciones_valor.csv'
    if ruta.exists():
        return pd.read_csv(ruta)
    return pd.DataFrame()