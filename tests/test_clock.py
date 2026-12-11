import numpy as np
import pandas as pd
import pytest
from taxi.online import online, Window, DAY
from taxi.metrics import metrics


def inputs():
    t = pd.Timestamp("2024-01-03")
    cal = pd.DataFrame(dict(t=t-pd.Timedelta(hours=2), end=t-pd.Timedelta(hours=1),
                            l=3., h=7., y=np.arange(1., 11.), id=range(10), g=0, slot=2))
    x = pd.DataFrame(dict(t=t+pd.to_timedelta([0, 1, 1, 3, 10, 11], unit="min"),
                          end=t+pd.to_timedelta([10, 3, 15, 20, 15, 22], unit="min"),
                          id=range(10, 16), l=3., h=7., y=[10., 2., 14., 17., 5., 11.], g=0, slot=2))
    return cal, x


def test_causal_and_resume(tmp_path):
    cal, x = inputs()
    def run(z, **opts):
        return online(cal, z, 80, [1, 7], [50], [.005], extra=(1, 50), **opts)
    result = run(x)
    altered = x.copy()
    altered.loc[0, "y"] = 100
    altered.loc[0, "end"] += pd.Timedelta(minutes=90)
    changed = run(altered)
    for k in result:
        np.testing.assert_array_equal(result[k][:5], changed[k][:5])
        assert len(set(result[k][:4])) == 1
    path = tmp_path / "snapshot"
    with pytest.raises(InterruptedError):
        run(x, checkpoint=path, interrupt=3)
    resumed = run(x, checkpoint=path)
    for k in result:
        np.testing.assert_array_equal(result[k], resumed[k])
    with pytest.raises(ValueError):
        run(altered, checkpoint=path)


def test_age_and_empty():
    w = Window(1)
    w.push(0, 8, 1, 2, 1.)
    w.advance(DAY)
    assert len(w.pool) == 1
    w.advance(DAY+1)
    assert not w.pool
    m = metrics(np.array([2, 3]), np.array([4, 0]), np.array([1, np.inf]), .2)
    assert m["empty"] == m["infinite"] == m["coverage"] == .5
    assert np.isnan(m["interval_score"]) and np.isinf(m["width"])
