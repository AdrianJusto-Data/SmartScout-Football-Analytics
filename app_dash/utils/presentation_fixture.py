"""Deterministic invented profiles, never reads local datasets."""
import pandas as pd
import numpy as np
from utils.similitud import FEATURES, ROLES_CONFIG

def synthetic_players():
    rows = []
    rng = np.random.default_rng(20261210)
    for i, (role, cfg) in enumerate(ROLES_CONFIG.items()):
        for j in range(3):
            n = i * 3 + j
            row = dict(Player=f'Synthetic Player {chr(65+i)}{chr(65+j)}', Player_ID=f'SYN-{n:03}',
                       Squad=f'Synthetic Club {j+1}', Liga_Nombre='Synthetic League',
                       Temporada='2025-2026', Primary_Position=cfg['familia'],
                       Age=19+j, Playing_Time_Min=900+100*j, altura_cm=175+j,
                       pie_habil='Right', valor_mercado_eur=[1000000,5000000,None][j],
                       Final_Score=int(rng.integers(55, 91)), TopRole1=role, TopRole1_Score=int(rng.integers(65, 96)),
                       TopRole2=role, TopRole2_Score=60, TopRole3=role, TopRole3_Score=50)
            for k, f in enumerate(FEATURES):
                row[f]=float(rng.integers(10, 96))
                row[f.removesuffix('_pct')]=round(row[f]/100, 2)
            rows.append(row)
    return pd.DataFrame(rows)
