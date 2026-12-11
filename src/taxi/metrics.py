import numpy as np


def components(y, l, u, alpha):
    empty = l > u
    w = np.maximum(0., u-l)
    hit = (l <= y) & (y <= u)
    value = w+(2/alpha)*(np.maximum(l-y, 0)+np.maximum(y-u, 0))
    return hit, w, np.where(empty, np.nan, value)


def metrics(y, l, u, alpha, groups=None):
    hit, w, value = components(y, l, u, alpha)
    empty = l > u
    valid = ~empty
    result = dict(n=len(y), coverage=hit.mean(), width=w.mean(), median=np.median(w),
                  p90=np.quantile(w, .9, method="higher"), interval_score=value.mean(),
                  empty=empty.mean(), infinite=np.isinf(w).mean(),
                  below=((y < l) & valid).mean(), above=((y > u) & valid).mean(),
                  deviation=abs(hit.mean()-(1-alpha)))
    if groups is not None:
        rates = [hit[groups == g].mean() for g in np.unique(groups) if (groups == g).sum() >= 200]
        result.update(worst=min(rates), max_dev=max(abs(v-(1-alpha)) for v in rates))
    return result
