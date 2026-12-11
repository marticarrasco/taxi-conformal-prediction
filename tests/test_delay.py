import numpy as np
from taxi.delay import trajectory


def test_overlaps_and_ties():
    a, s = trajectory(np.array([1, 1, 3, 5]), np.array([4, 3, 8, 7]),
                      np.arange(4), np.array([1, 0, 0, 1]), .2, .005)
    np.testing.assert_allclose(a, [.2, .2, .2, .197])
    assert (s["peak"], s["outstanding"], s["pending_errors"]) == (3, 2, 1)
