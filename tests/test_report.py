import numpy as np
from taxi.report import bootstrap, resamples, independent
from taxi.metrics import metrics
from taxi.sim import run


def test_pooled_bootstrap_and_metrics():
    index = resamples(3, 2)
    assert np.all((index[:, 1]-index[:, 0]) % 3 == 1)
    d = np.array([0, 0, 1, 2])
    y = np.array([0., 0., 9., 7.])
    manual = [np.mean(np.concatenate([y[d == i] for i in row])) for row in index]
    np.testing.assert_allclose(bootstrap(d, d >= 0, y, index), np.quantile(manual, [.025, .975]))
    l, u = np.ones(4), np.full(4, 8.)
    z = metrics(y, l, u, .2)
    assert z["coverage"] == .25 and z["interval_score"] == 14.5
    independent(y, l, u, .2, z)


def test_repeatable_synthetic():
    assert run(reps=1).equals(run(reps=1))
