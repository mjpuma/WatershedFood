"""Phase 1: crop composition, Hill profiles and nested spatial diversity.

All quantities describe reported MapSPAM allocations, not observed crop absence.
"""
import numpy as np

ORDERS = (0, 1, 2, 4, np.inf)

def profile(h):
    h = np.asarray(h, dtype=float)
    if h.ndim != 2 or not np.isfinite(h).all() or (h < 0).any():
        raise ValueError("Expected finite nonnegative unit-by-crop matrix")
    h = h[h.sum(axis=1) > 0]
    if not len(h):
        return []
    totals = h.sum(axis=1)
    w = totals / totals.sum()
    p = h / totals[:, None]
    pooled = w @ p
    out = []
    for q in ORDERS:
        if q == 0:
            alpha = w @ (p > 0).sum(axis=1)
            gamma = (pooled > 0).sum()
        elif q == 1:
            entropy = lambda x: -np.sum(x * np.log(np.where(x > 0, x, 1)), axis=-1)
            alpha = np.exp(w @ entropy(p))
            gamma = np.exp(entropy(pooled))
        elif np.isinf(q):
            alpha = 1 / p.max()
            gamma = 1 / pooled.max()
            # Limit of the area-weighted mean power sum, not average inverse dominance.
        else:
            alpha = (w @ (p**q).sum(axis=1))**(1/(1-q))
            gamma = (pooled**q).sum()**(1/(1-q))
        if gamma + 1e-9 < alpha:
            raise AssertionError("Diversity partition inequality")
        out.append(dict(order=str(q), alpha=float(alpha), gamma=float(gamma),
                        beta=float(gamma/alpha)))
    return out

def concentration(h):
    h = np.asarray(h, dtype=float)
    if h.ndim != 1 or not np.isfinite(h).all() or (h < 0).any():
        raise ValueError("Invalid crop vector")
    if h.sum() == 0:
        return {}
    p = np.sort(h[h > 0])[::-1] / h.sum()
    cumulative = np.cumsum(p)
    return {**{f"n{int(t*100)}": int(np.searchsorted(cumulative, t-1e-12)+1)
               for t in (.5,.8,.9,.95)}, "richness": len(p),
            "dominant_share": float(p[0])}
