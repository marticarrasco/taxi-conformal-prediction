"""Evaluación de parámetros congelados, sin reescritura de predicciones."""
import time
from pathlib import Path
import numpy as np
import pandas as pd
import psutil
from .data import read, before, build, zones_table
from .fit import LOCK, verify_lock, GRID
from .models import training, base, historical
from .online import bands
from .io import atomic, sha, save, load, stamp

MAIN = ["B0", "B1", "M1", "M2", "M3", "M4", "M5", "M6", "M7"]
ABLATIONS = ["Walt", "Kalt", "Slot", "Half"]


def predict(cal, x, train, percent, choice, checkpoint=None):
    w, k, gamma = choice["window"], choice["kappa"], choice["gamma"]
    other_w = next(v for v in GRID["windows"] if v != w)
    other_k = next(v for v in GRID["kappas"] if v != k)
    result = bands(cal, x, percent, windows=GRID["windows"], kappas=GRID["kappas"],
                   gammas=[gamma], extra=(w, k), checkpoint=checkpoint)
    l, med, u = historical(train, x, percent, choice["support"])
    result["B0"] = l, u
    names = dict(M4=f"G{w}", M5=f"L{w}", M6=f"M{w}_{k}", M7=f"A{gamma}",
                 Walt=f"M{other_w}_{k}", Kalt=f"M{w}_{other_k}", Slot="slot", Half="half")
    z = x.copy()
    z["histmed"] = med
    common = train.groupby(["o", "d"]).size()
    z["frequent"] = pd.MultiIndex.from_frame(z[["o", "d"]]).isin(common[common >= 100].index)
    zones, _ = zones_table()
    for col in ["o", "d"]:
        z["borough_"+col] = z[col].map(zones)
        assert not z["borough_"+col].isna().any()
    for key in MAIN+ABLATIONS:
        z[key+"_l"], z[key+"_u"] = result[names.get(key, key)]
    return z


def main():
    start = time.perf_counter()
    choice = verify_lock()
    config_hash = sha(LOCK)
    for m in [4, 5, 6]:
        build(m)
    train = training()
    cal = before(read(4), "2024-05-01")
    x = read(5, 6)
    for percent in [80, 90]:
        dst = Path(f"results/predictions/test{percent}.parquet")
        state = Path(f"checkpoints/test{percent}.json")
        meta = dict(config=config_hash, inputs=[sha(f"data/processed/{i}.parquet") for i in [4, 5, 6]])
        if state.exists():
            st = load(state)
            assert st["spec"] == meta
            if dst.exists():
                assert st["digest"] == sha(dst)
                print("Conservadas predicciones verificadas", percent)
                continue
        if dst.exists():
            raise FileExistsError(dst)
        print("Inicio", percent, "n", len(x), flush=True)
        z = predict(base(cal, percent), base(x, percent), train, percent, choice,
                    checkpoint=f"checkpoints/stream{percent}.pkl")
        assert z.id.is_unique and z.id.equals(x.id) and not z.isna().any().any()
        tmp = dst.with_suffix(".pending.parquet")
        atomic(tmp, lambda p: z.to_parquet(p, index=False))
        pd.testing.assert_frame_equal(pd.read_parquet(tmp), z)
        digest = sha(tmp)
        save(state, dict(spec=meta, digest=digest))
        tmp.rename(dst)
        print("Guardado", percent, digest, flush=True)
    record = Path("results/runs/evaluation.json")
    if not record.exists():
        save(record, stamp("evaluate", start, id="T2026", config=config_hash, data=meta["inputs"],
             calibration=len(cal), evaluation=len(x), status="predictions_verified",
             outputs={str(p): sha(f"results/predictions/test{p}.parquet") for p in (80, 90)},
             peak_mib=round(getattr(psutil.Process().memory_info(), "peak_wset",
                                    psutil.Process().memory_info().rss)/2**20, 1)))


if __name__ == "__main__":
    main()
