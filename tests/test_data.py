import numpy as np
import pandas as pd
from taxi.data import before, clean, features, indices


def test_sampling():
    x = indices(80000, 1)
    assert np.array_equal(x, indices(80000, 1))
    assert len(set(x)) == 50000
    assert not np.array_equal(x, indices(80000, 2))


def test_cutoffs_and_leakage():
    t = pd.to_datetime(["2024-03-01 07:00", "2024-03-10 01:59", "2024-03-31 23:57",
                        "2024-04-01 00:00", "2024-03-02 12:00", "2024-03-01 06:00"])
    raw = pd.DataFrame(dict(t=t, end=t+pd.to_timedelta([3, 62, 3, 2, 0, 5], unit="min"),
                            id=range(6), o=1, d=[2, 2, 2, 2, 2, 264], fare=99))
    x, flow = clean(raw, 3, {1, 2})
    assert x.id.tolist() == [0, 2] and flow["dst"] == 1
    assert x.y.tolist() == [3, 3] and x.g.tolist() == [0, 2]
    assert before(x, "2024-04-01").id.tolist() == [0]
    assert list(features(x)) == ["o", "d", "hour", "minute", "dow"]
    pd.testing.assert_frame_equal(features(x), features(x.assign(end=t[0], y=777, fare=1)))
