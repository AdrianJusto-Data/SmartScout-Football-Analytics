"""M8 exploratory clustering; caller supplies one positional training cohort."""
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

def _matrix(rows):
    x = np.asarray(rows, dtype=float)
    if x.ndim != 2 or x.shape[1] != 13 or not len(x) or not np.isfinite(x).all():
        raise ValueError("Expected nonempty finite 13-feature matrix")
    return x

def fit_archetypes(train, k=3):
    x = _matrix(train)
    if type(k) is not int or k < 2 or len(np.unique(x, axis=0)) < k:
        raise ValueError("Insufficient distinct training profiles")
    scaler = StandardScaler().fit(x)
    model = KMeans(n_clusters=k, random_state=42, n_init=20).fit(scaler.transform(x))
    return scaler, model

def assign(fitted, rows):
    scaler, model = fitted
    return model.predict(scaler.transform(_matrix(rows)))
