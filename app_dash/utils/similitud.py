"""
app_dash/utils/similitud.py
SmartScout · Módulo de similitud (KNN coseno)

Lógica pura extraída de 07_similitud_jugadores.py para ser reutilizada
por el CLI (02_codigo/FASE_07_.../07_similitud_jugadores.py) y por la
app Dash (app_dash/pages/*.py).

No tiene efectos secundarios: no lee ni escribe ficheros.
"""
import re
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
from sklearn.neighbors import NearestNeighbors


# ─── Features y metadatos ─────────────────────────────────────
FEATURES_INFO = {
    'Gls90_pct':          {'nombre': 'Goles/90', 'desc': 'Goles por 90 min, ajustado por liga.', 'inversa': False},
    'Ast90_pct':          {'nombre': 'Asistencias/90', 'desc': 'Asistencias por 90 min.', 'inversa': False},
    'Shots90_pct':        {'nombre': 'Tiros/90', 'desc': 'Tiros totales por 90 min.', 'inversa': False},
    'SoT90_pct':          {'nombre': 'Tiros a puerta/90', 'desc': 'Tiros a puerta por 90 min.', 'inversa': False},
    'SCA90_pct':          {'nombre': 'SCA/90', 'desc': 'Shot-Creating Actions por 90 min. GAP: sin datos.', 'inversa': False},
    'GCA90_pct':          {'nombre': 'GCA/90', 'desc': 'Goal-Creating Actions por 90 min. GAP: sin datos.', 'inversa': False},
    'Int90_pct':          {'nombre': 'Intercepciones/90', 'desc': 'Intercepciones por 90 min.', 'inversa': False},
    'TklW90_pct':         {'nombre': 'Entradas ganadas/90', 'desc': 'Tackles ganados por 90 min.', 'inversa': False},
    'Fls90_pct':          {'nombre': 'Faltas cometidas/90', 'desc': 'Faltas por 90 min. MENOS es mejor.', 'inversa': True},
    'Fld90_pct':          {'nombre': 'Faltas recibidas/90', 'desc': 'Faltas recibidas por 90 min.', 'inversa': False},
    'CrdY90_pct':         {'nombre': 'Amarillas/90', 'desc': 'Amarillas por 90 min. MENOS es mejor.', 'inversa': True},
    'CrdR90_pct':         {'nombre': 'Rojas/90', 'desc': 'Rojas por 90 min. MENOS es mejor.', 'inversa': True},
    'ShotAccuracy_pct':   {'nombre': 'Precisión de tiro', 'desc': 'SoT/Shots.', 'inversa': False},
    'GoalEfficiency_pct': {'nombre': 'Eficiencia goleadora', 'desc': 'Gls/Shots.', 'inversa': False},
}
FEATURES = list(FEATURES_INFO.keys())

FEATURES_DESTACADAS_DEFAULT = [
    'Gls90_pct', 'Ast90_pct', 'SCA90_pct',
    'Int90_pct', 'TklW90_pct', 'ShotAccuracy_pct',
]

FAMILIAS_VALIDAS = (
    'DF_Central', 'DF_Lateral',
    'MF_Defensivo', 'MF_Ofensivo',
    'FW_Banda', 'FW_Centro',
)

BANDAS_GRUESAS = [
    (90, 'Top 10%'), (80, 'Top 20%'), (70, 'Top 30%'),
    (50, 'Alto'), (30, 'Medio'), (10, 'Bajo'), (0, 'Muy bajo'),
]
BANDAS_FINAS = [
    (95, 'Top 5%'), (90, 'Top 10%'), (85, 'Top 15%'), (80, 'Top 20%'),
    (75, 'Top 25%'), (70, 'Top 30%'), (60, 'Alto'), (40, 'Medio'),
    (30, 'Bajo'), (20, 'Muy bajo'), (10, 'Bottom 20%'),
    (5, 'Bottom 10%'), (0, 'Bottom 5%'),
]

ROLES_CONFIG = {
    'Central_Defensivo':   {'familia': 'DF_Central',  'modelos': ['Antonio Rüdiger', 'Kalidou Koulibaly', 'William Saliba']},
    'Central_Completo':    {'familia': 'DF_Central',  'modelos': ['Virgil van Dijk', 'Rúben Dias', 'Alessandro Bastoni']},
    'Central_Salida':      {'familia': 'DF_Central',  'modelos': ['David Alaba', 'Marquinhos', 'Jules Koundé']},
    'Lateral_Ofensivo':    {'familia': 'DF_Lateral',  'modelos': ['Trent Alexander-Arnold', 'Andy Robertson', 'Theo Hernández']},
    'Lateral_Defensivo':   {'familia': 'DF_Lateral',  'modelos': ['Kyle Walker', 'Aaron Wan-Bissaka', 'Giovanni Di Lorenzo']},
    'Carrilero':           {'familia': 'DF_Lateral',  'modelos': ['Achraf Hakimi', 'Federico Dimarco', 'Jeremie Frimpong']},
    'Pivote_Defensivo':    {'familia': 'MF_Defensivo', 'modelos': ['Casemiro', 'Aurélien Tchouaméni', 'Manuel Ugarte']},
    'Pivote_Moderno':      {'familia': 'MF_Defensivo', 'modelos': ['Rodri', 'Joshua Kimmich', 'Declan Rice']},
    'Interior_Creativo':   {'familia': 'MF_Ofensivo', 'modelos': ['Kevin De Bruyne', 'Martin Ødegaard', 'Bruno Fernandes']},
    'Mediapunta':          {'familia': 'MF_Ofensivo', 'modelos': ['Jude Bellingham', 'Phil Foden', 'Florian Wirtz']},
    'Box_to_Box':          {'familia': 'MF_Ofensivo', 'modelos': ['Federico Valverde', 'Nicolò Barella', 'Leon Goretzka']},
    'Extremo_Goleador':    {'familia': 'FW_Banda',    'modelos': ['Mohamed Salah', 'Son Heung-min', 'Leroy Sané']},
    'Extremo_Clasico':     {'familia': 'FW_Banda',    'modelos': ['Jeremy Doku', 'Rafael Leão', 'Kingsley Coman']},
    'Extremo_Invertido':   {'familia': 'FW_Banda',    'modelos': ['Bukayo Saka', 'Vinícius Júnior', 'Riyad Mahrez']},
    'Ariete':              {'familia': 'FW_Centro',   'modelos': ['Robert Lewandowski', 'Ciro Immobile', 'Victor Osimhen']},
    'Delantero_Total':     {'familia': 'FW_Centro',   'modelos': ['Erling Haaland', 'Harry Kane', 'Karim Benzema']},
    'Segundo_Delantero':   {'familia': 'FW_Centro',   'modelos': ['Antoine Griezmann', 'Paulo Dybala', 'Roberto Firmino']},
}


# ─── Normalización y parseo ────────────────────────────────────
def normalizar_nombre(nombre) -> str:
    if pd.isna(nombre):
        return ''
    s = str(nombre).lower()
    reemplazos = {'á':'a','é':'e','í':'i','ó':'o','ú':'u',
                  'à':'a','è':'e','ì':'i','ò':'o','ù':'u',
                  'ä':'a','ë':'e','ï':'i','ö':'o','ü':'u',
                  'ñ':'n','ç':'c','ß':'ss','ø':'o','å':'a'}
    for k, v in reemplazos.items():
        s = s.replace(k, v)
    s = re.sub(r'[^a-z\s]', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def parse_age(age):
    if pd.isna(age):
        return np.nan
    s = str(age).strip()
    if '-' in s:
        s = s.split('-')[0]
    return pd.to_numeric(s, errors='coerce')


def parse_altura(valor):
    if pd.isna(valor):
        return np.nan
    s = str(valor).lower().replace('cm', '').replace('m', '').strip()
    try:
        v = float(s)
    except ValueError:
        return np.nan
    if 1.0 <= v <= 2.5:
        v *= 100
    return v if 140 <= v <= 220 else np.nan


def parse_range_str(s, tipo=float):
    if s is None:
        return None, None
    s = str(s).strip()
    if not s:
        return None, None
    if '-' in s:
        parts = s.split('-', 1)
        lo = parts[0].strip()
        hi = parts[1].strip()
        return (tipo(lo) if lo else None), (tipo(hi) if hi else None)
    v = tipo(s)
    return v, v


def banda_de_percentil(pct, bandas, inversa=False):
    if pd.isna(pct):
        return 'Sin datos'
    if inversa:
        pct = 100 - pct
    for umbral, etiqueta in bandas:
        if pct >= umbral:
            return f'{etiqueta} (↓)' if inversa else etiqueta
    return f'{bandas[-1][1]} (↓)' if inversa else bandas[-1][1]


def parse_pct_filtro(spec: str) -> tuple:
    if ':' not in spec:
        raise ValueError(f"Formato inválido: '{spec}'. Usa FEATURE:UMBRAL.")
    feat, val = spec.split(':', 1)
    feat = feat.strip()
    try:
        val = float(val.strip())
    except ValueError:
        raise ValueError(f"Umbral no numérico en '{spec}'.")
    if not (0 <= val <= 100):
        raise ValueError(f"Umbral fuera de [0,100] en '{spec}'.")
    if feat not in FEATURES:
        raise ValueError(f"Feature desconocida: '{feat}'.")
    return feat, val


# ─── Carga y preparación ──────────────────────────────────────
def cargar_dataset(candidatos: list) -> pd.DataFrame:
    """Carga el primer fichero que exista de la lista (Parquet preferente)."""
    for ruta in candidatos:
        if ruta.exists():
            if ruta.suffix == '.parquet':
                return pd.read_parquet(ruta)
            return pd.read_csv(ruta, low_memory=False)
    raise FileNotFoundError(
        f"No existe ninguno de: {[str(c) for c in candidatos]}"
    )

def preparar_features(df: pd.DataFrame) -> pd.DataFrame:
    for f in FEATURES:
        if f not in df.columns:
            df[f] = 0.0
            continue
        df[f] = pd.to_numeric(df[f], errors='coerce')
        df[f] = df[f].replace([np.inf, -np.inf], np.nan)
        df[f] = df.groupby('Primary_Position')[f].transform(lambda x: x.fillna(x.mean()))
        df[f] = df[f].fillna(0.0)
    return df


# ─── Vectores de referencia ────────────────────────────────────
def vector_de_jugador(df: pd.DataFrame, nombre: str,
                      strategy: str = 'max-minutes') -> tuple:
    pn = normalizar_nombre(nombre)
    cand = df[df['_pn'] == pn]
    if cand.empty:
        cand = df[df['_pn'].str.contains(pn, na=False)]
    if cand.empty:
        raise ValueError(f"Jugador no encontrado: '{nombre}'")

    if 'Playing_Time_Min' in cand.columns:
        cand = cand.assign(_min=pd.to_numeric(cand['Playing_Time_Min'],
                                              errors='coerce').fillna(0))
        cand_ord = cand.sort_values('_min', ascending=False)

        if strategy == 'weighted-avg-3' and len(cand_ord) >= 2:
            top = cand_ord.head(3).copy()
            pesos = top['_min'].to_numpy(dtype=float)
            if pesos.sum() < 1e-6:
                vector = top[FEATURES].to_numpy(dtype=float).mean(axis=0)
                pesos_info = None
            else:
                pesos_norm = pesos / pesos.sum()
                feat_mat = top[FEATURES].to_numpy(dtype=float)
                vector = (feat_mat * pesos_norm[:, None]).sum(axis=0)
                pesos_info = [round(float(p), 3) for p in pesos_norm]
            fila = top.iloc[0]
            n_filas = len(top)
            temporadas = top['Temporada'].tolist() if 'Temporada' in top.columns else []
            equipos = top['Squad'].tolist() if 'Squad' in top.columns else []
        else:
            fila = cand_ord.iloc[0]
            vector = fila[FEATURES].to_numpy(dtype=float)
            n_filas = 1
            pesos_info = None
            temporadas = [fila.get('Temporada', '')]
            equipos = [fila.get('Squad', '')]
    else:
        fila = cand.iloc[0]
        vector = fila[FEATURES].to_numpy(dtype=float)
        n_filas = 1
        pesos_info = None
        temporadas = []
        equipos = []

    info = {
        'Player': fila.get('Player', nombre),
        'Squad': fila.get('Squad', ''),
        'Liga_Nombre': fila.get('Liga_Nombre', ''),
        'Temporada': temporadas[0] if temporadas else fila.get('Temporada', ''),
        'Temporadas_usadas': temporadas,
        'Equipos_usados': equipos,
        'Primary_Position': fila.get('Primary_Position', ''),
        'TopRole1': fila.get('TopRole1', ''),
        'reference_strategy': strategy,
        'n_filas_usadas': n_filas,
        'pesos': pesos_info,
        'features': {f: round(float(vector[i]), 2) for i, f in enumerate(FEATURES)},
    }
    return vector, info


def vector_de_rol(df: pd.DataFrame, rol: str) -> tuple:
    if rol not in ROLES_CONFIG:
        raise ValueError(f"Rol desconocido: '{rol}'. Disponibles: {sorted(ROLES_CONFIG.keys())}")
    cfg = ROLES_CONFIG[rol]
    modelos_norm = {normalizar_nombre(m) for m in cfg['modelos']}
    filas = df[df['_pn'].isin(modelos_norm)]
    if len(filas) < 2:
        raise ValueError(f"Rol '{rol}': solo {len(filas)} filas de modelos.")
    vector = filas[FEATURES].mean().to_numpy(dtype=float)
    info = {
        'Rol': rol,
        'Familia': cfg['familia'],
        'Modelos': cfg['modelos'],
        'Modelos_encontrados': int(filas['_pn'].nunique()),
        'Filas_usadas': len(filas),
        'features_centroide': {f: round(float(vector[i]), 2)
                               for i, f in enumerate(FEATURES)},
    }
    return vector, info


# ─── Filtros ──────────────────────────────────────────────────
def aplicar_filtros(df: pd.DataFrame, args, info_ref: Optional[dict] = None) -> tuple:
    """args es un Namespace o dict con: age, age_min, age_max, altura,
    altura_min, altura_max, min_minutes, liga, season, valor_max,
    min_pct, max_pct, family, same_family, mode."""
    df = df.copy()
    resumen = {'n_inicial': len(df), 'filtros': []}

    df['_age'] = df['Age'].apply(parse_age) if 'Age' in df.columns else np.nan
    df['_min'] = (pd.to_numeric(df['Playing_Time_Min'], errors='coerce')
                  if 'Playing_Time_Min' in df.columns else np.nan)
    df['_alt'] = df['altura_cm'].apply(parse_altura) if 'altura_cm' in df.columns else np.nan

    def aplicar(mask, etiqueta):
        nonlocal df
        antes = len(df)
        df = df[mask]
        resumen['filtros'].append({
            'filtro': etiqueta, 'antes': antes,
            'despues': len(df), 'eliminados': antes - len(df),
        })

    if getattr(args, 'age', None):
        lo, hi = parse_range_str(args.age, float)
        if lo is not None: aplicar(df['_age'] >= lo, f'age≥{lo}')
        if hi is not None: aplicar(df['_age'] <= hi, f'age≤{hi}')
    else:
        if getattr(args, 'age_min', None) is not None:
            aplicar(df['_age'] >= args.age_min, f'age≥{args.age_min}')
        if getattr(args, 'age_max', None) is not None:
            aplicar(df['_age'] <= args.age_max, f'age≤{args.age_max}')

    if getattr(args, 'altura', None):
        lo, hi = parse_range_str(args.altura, float)
        if lo is not None: aplicar(df['_alt'] >= lo, f'altura≥{lo}cm')
        if hi is not None: aplicar(df['_alt'] <= hi, f'altura≤{hi}cm')
    else:
        if getattr(args, 'altura_min', None) is not None:
            aplicar(df['_alt'] >= args.altura_min, f'altura≥{args.altura_min}cm')
        if getattr(args, 'altura_max', None) is not None:
            aplicar(df['_alt'] <= args.altura_max, f'altura≤{args.altura_max}cm')

    if getattr(args, 'min_minutes', None) is not None:
        aplicar(df['_min'] >= args.min_minutes, f'min≥{args.min_minutes}')
    if getattr(args, 'liga', None):
        aplicar(df['Liga_Nombre'].isin(args.liga), f'liga∈{args.liga}')
    if getattr(args, 'season', None):
        aplicar(df['Temporada'].isin(args.season), f'season∈{args.season}')
    if getattr(args, 'valor_max', None) is not None and 'valor_mercado_eur' in df.columns:
        vm = pd.to_numeric(df['valor_mercado_eur'], errors='coerce')
        aplicar(vm <= args.valor_max * 1_000_000, f'valor≤{args.valor_max}M€')

    for spec in (getattr(args, 'min_pct', None) or []):
        feat, umbral = parse_pct_filtro(spec)
        aplicar(df[feat] >= umbral, f'{feat}≥{umbral}')
    for spec in (getattr(args, 'max_pct', None) or []):
        feat, umbral = parse_pct_filtro(spec)
        aplicar(df[feat] <= umbral, f'{feat}≤{umbral}')

    familias = None
    if getattr(args, 'family', None):
        familias = list(args.family)
    elif getattr(args, 'same_family', False) and info_ref is not None:
        if args.mode == 'player':
            fam = info_ref.get('Primary_Position')
            if fam and fam in FAMILIAS_VALIDAS:
                familias = [fam]
        elif args.mode == 'role':
            fam = info_ref.get('Familia')
            if fam:
                familias = [fam]

    if familias:
        familias = [f for f in familias if f in FAMILIAS_VALIDAS]
        if familias:
            aplicar(df['Primary_Position'].isin(familias), f'familia∈{familias}')

    return df.reset_index(drop=True), resumen


# ─── Búsqueda ─────────────────────────────────────────────────
def buscar_similares(df: pd.DataFrame, vector_ref: np.ndarray,
                     top_n: int, excluir_norm: Optional[str] = None) -> pd.DataFrame:
    X = df[FEATURES].to_numpy(dtype=float)

    mask_keep = np.ones(len(df), dtype=bool)
    if excluir_norm:
        mask_keep = df['_pn'].to_numpy() != excluir_norm

    X_fil = X[mask_keep]
    df_fil = df[mask_keep].reset_index(drop=True)

    if len(df_fil) == 0:
        return pd.DataFrame()

    nn = NearestNeighbors(
        n_neighbors=min(top_n, len(df_fil)),
        metric='cosine',
        algorithm='brute',
    )
    nn.fit(X_fil)
    dist, idx = nn.kneighbors(vector_ref.reshape(1, -1))
    dist, idx = dist[0], idx[0]

    res = df_fil.iloc[idx].copy()
    res['Similitud_pct'] = np.round((1.0 - dist) * 100, 2)
    return res


# ─── Post-proceso ─────────────────────────────────────────────
def enriquecer_con_bandas(res: pd.DataFrame, features_bandas: list,
                          bandas_tabla: list, incluir_valores: bool = True) -> pd.DataFrame:
    res = res.copy()
    for f in features_bandas:
        if f not in res.columns:
            continue
        inversa = FEATURES_INFO.get(f, {}).get('inversa', False)
        if incluir_valores:
            res[f] = res[f].round(1)
        banda_col = f.replace('_pct', '_banda')
        res[banda_col] = res[f].apply(
            lambda v: banda_de_percentil(v, bandas_tabla, inversa)
        )
    return res


def construir_columnas_salida(res: pd.DataFrame, features_bandas: list,
                              with_values: bool, with_all_values: bool) -> list:
    base = ['Player', 'Age', '_alt', 'Squad', 'Liga_Nombre', 'Temporada',
            'Primary_Position', 'TopRole1', 'Similitud_pct']
    base = [c for c in base if c in res.columns]
    if 'Final_Score' in res.columns:
        base.append('Final_Score')

    feats_vals = FEATURES if with_all_values else features_bandas
    bloque = []
    for f in feats_vals:
        if with_values and f in res.columns:
            bloque.append(f)
        banda_col = f.replace('_pct', '_banda')
        if banda_col in res.columns:
            bloque.append(banda_col)
    return base + bloque

# ─── Rating por posición (0-100) ───────────────────────────────
PESOS_RATING = {
    'DF_Central': {
        'Int90_pct': 0.25, 'TklW90_pct': 0.20,
        'inv:Fls90_pct': 0.10, 'inv:CrdY90_pct': 0.10,
        'inv:CrdR90_pct': 0.05,
        'Ast90_pct': 0.05, 'Gls90_pct': 0.05,
        'Shots90_pct': 0.05, 'SoT90_pct': 0.05,
        'ShotAccuracy_pct': 0.05, 'GoalEfficiency_pct': 0.05,
    },
    'DF_Lateral': {
        'Int90_pct': 0.15, 'TklW90_pct': 0.15,
        'Ast90_pct': 0.20, 'Gls90_pct': 0.05,
        'inv:Fls90_pct': 0.10, 'inv:CrdY90_pct': 0.05,
        'inv:CrdR90_pct': 0.05, 'Fld90_pct': 0.05,
        'Shots90_pct': 0.05, 'SoT90_pct': 0.05,
        'ShotAccuracy_pct': 0.05, 'GoalEfficiency_pct': 0.05,
    },
    'MF_Defensivo': {
        'Int90_pct': 0.20, 'TklW90_pct': 0.20,
        'Ast90_pct': 0.15, 'inv:Fls90_pct': 0.10,
        'inv:CrdY90_pct': 0.05, 'inv:CrdR90_pct': 0.05,
        'Gls90_pct': 0.05, 'Shots90_pct': 0.05,
        'SoT90_pct': 0.05, 'ShotAccuracy_pct': 0.05,
        'GoalEfficiency_pct': 0.05,
    },
    'MF_Ofensivo': {
        'Gls90_pct': 0.20, 'Ast90_pct': 0.20,
        'Shots90_pct': 0.10, 'SoT90_pct': 0.10,
        'ShotAccuracy_pct': 0.10, 'GoalEfficiency_pct': 0.10,
        'Int90_pct': 0.05, 'TklW90_pct': 0.05,
        'inv:Fls90_pct': 0.05, 'inv:CrdY90_pct': 0.05,
    },
    'FW_Banda': {
        'Gls90_pct': 0.25, 'Ast90_pct': 0.20,
        'Shots90_pct': 0.15, 'SoT90_pct': 0.15,
        'ShotAccuracy_pct': 0.10, 'GoalEfficiency_pct': 0.10,
        'Fld90_pct': 0.05,
    },
    'FW_Centro': {
        'Gls90_pct': 0.35, 'Ast90_pct': 0.10,
        'Shots90_pct': 0.15, 'SoT90_pct': 0.10,
        'ShotAccuracy_pct': 0.15, 'GoalEfficiency_pct': 0.15,
    },
}


def calcular_position_rating(df: pd.DataFrame) -> pd.Series:
    """Rating 0-100 por familia, ponderando las features de su zona.

    - Usa las 12 features activas (SCA90/GCA90 fuera por gap).
    - Invierte Fls90, CrdY90, CrdR90 (menos es mejor).
    - Pondera según importancia por familia (un central pesa más por
      defensa, un delantero por ataque).
    - Ignora features ausentes o NaN (normaliza por la suma de pesos
      efectivamente usados).
    """
    def _calc(row):
        fam = row.get('Primary_Position', '')
        pesos = PESOS_RATING.get(fam)
        if not pesos:
            return np.nan
        total = 0.0
        peso_sum = 0.0
        for key, w in pesos.items():
            inv = key.startswith('inv:')
            col = key[4:] if inv else key
            if col not in row or pd.isna(row[col]):
                continue
            val = float(row[col])
            if inv:
                val = 100.0 - val
            total += val * w
            peso_sum += w
        if peso_sum == 0:
            return np.nan
        return round(total / peso_sum, 1)

    return df.apply(_calc, axis=1)