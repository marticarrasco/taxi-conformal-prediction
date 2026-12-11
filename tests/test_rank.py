from itertools import permutations
import numpy as np
import pytest
from taxi.conformal import quant, adaptive, ordered, score, interval, mixture


def test_rank():
    assert quant(range(1, 10), .2) == 8
    assert quant([1]*9, .2) == 1
    assert quant([1, 2], .2) == np.inf
    assert quant([], .1) == np.inf
    for a in [0, 1, -.1]:
        with pytest.raises(ValueError):
            quant([1], a)
    for x, expected in [([1, 2, 3, 4, 5], .8), ([1]*5, 1)]:
        assert np.mean([p[-1] <= quant(sorted(p[:-1]), .2) for p in permutations(x)]) == expected
    assert adaptive([], 0) == np.inf and adaptive([], 1) == -np.inf


def test_cqr():
    l, u = ordered(14, 8)
    np.testing.assert_array_equal(score(l, u, np.array([10, 17])), [-2, 3])
    assert interval(l, u, -2) == (10, 12)
    assert interval(l, u, -4) == (12, 10)


def test_mixed_cdf():
    rng = np.random.default_rng(2026)
    for n in range(1, 50):
        pool = sorted(rng.integers(-4, 8, n))
        for g in [[], pool[::3], pool]:
            for k in (1, 10, 50):
                for p in (50, 80, 90):
                    expected = min(v for v in pool if 100*(n*sum(x <= v for x in g)
                                   + k*sum(x <= v for x in pool)) >= p*n*(len(g)+k))
                    assert mixture(pool, g, k, p) == expected
