"""Estadísticos de orden. Los argumentos de quant y mixture están ordenados."""
from math import ceil, inf
from fractions import Fraction
from bisect import bisect_right
import numpy as np


def quant(scores, alpha):
    if not 0 < alpha < 1:
        raise ValueError("alpha")
    k = ceil((len(scores)+1)*(1-Fraction(str(alpha))))
    return scores[k-1] if k <= len(scores) else inf


def adaptive(scores, alpha):
    if alpha <= 0:
        return inf
    if alpha >= 1:
        return -inf
    k = ceil((len(scores)+1)*(1-alpha))
    return scores[k-1] if k <= len(scores) else inf


def mixture(pool, group, kappa, percent):
    """Inversión exacta a nivel percent/100. group es submulticonjunto de pool."""
    if kappa <= 0 or not 0 < percent < 100:
        raise ValueError("masa no válida")
    n, m = len(pool), len(group)
    if not n:
        return inf
    lo, hi = 0, n-1
    cutoff = percent*n*(m+kappa)
    while lo < hi:
        mid = (lo+hi)//2
        value = pool[mid]
        count = n*group.bisect_right(value) if hasattr(group, "bisect_right") else n*bisect_right(group, value)
        # En empates basta el primer índice que cruce, incluso dentro de un salto.
        if 100*(count+kappa*(mid+1)) >= cutoff:
            hi = mid
        else:
            lo = mid+1
    return pool[lo]


def ordered(l, u):
    return np.minimum(l, u), np.maximum(l, u)


def score(l, u, y):
    return np.maximum(l-y, y-u)


def interval(l, u, correction):
    return np.maximum(0., l-correction), u+correction
