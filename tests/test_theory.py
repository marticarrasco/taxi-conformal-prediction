import numpy as np
from taxi.theory import width, loss, q


def test_exponential():
    u = np.linspace(0, .19999, 5000)
    assert np.all(np.diff(width(u)) > 0)
    np.testing.assert_allclose(width(np.array([0, .1])), 10*np.log([5, 9]))
    np.testing.assert_allclose(np.exp(-q(u)/10)-np.exp(-q(u+.8)/10), .8)


def test_pinball_atoms():
    np.testing.assert_allclose(loss(np.array([-3, 3]), .9), [.3, 2.7])
    a = np.arange(-3, 8)
    risks = [loss(np.array([0, 1, 1, 5])-v, .5).mean() for v in a]
    assert a[np.argmin(risks)] == 1
