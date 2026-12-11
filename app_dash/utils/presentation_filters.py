"""UI eligibility only; no shared data contract or score changes."""
import pandas as pd
import numpy as np

def budget_mask(values, maximum_millions):
    numeric = pd.to_numeric(values, errors='coerce')
    return (numeric.notna() & np.isfinite(numeric) & (numeric > 0) &
            (numeric <= float(maximum_millions) * 1_000_000)).fillna(False)
