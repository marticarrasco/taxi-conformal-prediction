from pathlib import Path
import numpy as np
import pandas as pd
import lightgbm as lgb
from .data import features, read, before
from .io import atomic, sha, save, load

LEVELS = [5, 10, 50, 90, 95]
PARAMS = dict(objective="quantile", num_leaves=31, learning_rate=.08,
              min_data_in_leaf=50, num_threads=2, seed=2026, deterministic=True,
              force_col_wise=True, verbosity=-1)


def training():
    return before(read(1, 2), "2024-03-01")


def train():
    x = training()
    ds = lgb.Dataset(features(x), label=x.y, categorical_feature=["o", "d"], free_raw_data=False)
    for level in LEVELS:
        path = Path(f"models/q{level}.txt")
        if not path.exists():
            model = lgb.train(dict(PARAMS, alpha=level/100), ds, num_boost_round=110)
            atomic(path, lambda p: model.save_model(str(p)))
        m = lgb.Booster(model_file=str(path))
        assert m.num_trees() == 110 and m.feature_name() == features(x).columns.tolist()
        print(level, len(x), sha(path), flush=True)


def predict(x, level):
    m = lgb.Booster(model_file=f"models/q{level}.txt")
    return m.predict(features(x), num_threads=2)


def base(x, percent):
    a = (100-percent)//2
    l, h = predict(x, a), predict(x, 100-a)
    z = x.copy()
    z["cross"] = l > h
    z["l"], z["h"], z["med"] = np.minimum(l, h), np.maximum(l, h), predict(x, 50)
    return z


def historical(train, x, percent, support):
    a = (100-percent)/200
    levels = [a, .5, 1-a]
    pred = np.tile(train.y.quantile(levels).to_numpy(), (len(x), 1))
    for keys in [["slot"], ["o"], ["o", "d"], ["o", "d", "slot"]]:
        groups = train.groupby(keys).y
        table = groups.quantile(levels, interpolation="higher").unstack()
        table = table[groups.size() >= support]
        values = x[keys].merge(table.reset_index(), how="left", on=keys,
                               sort=False, validate="m:1")[levels].to_numpy()
        ok = np.isfinite(values[:, 0])
        pred[ok] = values[ok]
    return pred.T


if __name__ == "__main__":
    train()
