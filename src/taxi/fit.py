"""Selección solo en marzo. No se consultan meses posteriores."""
from pathlib import Path
import hashlib
import time
import numpy as np
import pandas as pd
from .io import csv, save, load, stamp, sha, atomic
from .data import read, before
from .models import LEVELS, PARAMS, base, historical, training, train
from .online import bands
from .metrics import metrics

LOCK = Path("configs/frozen.json")
GRID = dict(windows=[1, 7], kappas=[50, 1000], gammas=[.001, .005])
SUPPORT = [5, 20]
PROTOCOL = dict(primary=80, secondary=90, train=[1, 2], tune=3, calibration=4, test=[5, 6],
                validation_from="2024-03-15", year=2024, sample=50000, seed=2026,
                min_n=200, frequent_n=100, bootstrap=1000, blocks=[1, 7],
                tolerance=dict(coverage=.78, max_dev=.05),
                sensitivity=["other_window", "other_kappa", "three_hour", "even_id_feedback",
                             "1_to_180_evaluation"], grid=GRID, support=SUPPORT,
                selection="excess, interval_score, width, name", model=PARAMS, trees=110)


def digests():
    hashes = {}
    for stem in ["data", "models", "conformal", "fit", "online", "metrics", "evaluate"]:
        f = Path(f"src/taxi/{stem}.py")
        hashes[str(f.as_posix())] = hashlib.sha256(f.read_text("utf8").encode()).hexdigest()
    for m in [1, 2, 3]:
        hashes[f"month_{m}"] = load(f"results/data{m}.json")["processed"]
    for q in LEVELS:
        hashes[f"model_{q}"] = sha(f"models/q{q}.txt")
    return hashes


def verify_lock():
    cfg = load(LOCK)
    if cfg["protocol"] != PROTOCOL or cfg["inputs"] != digests():
        raise ValueError("Configuración o entradas cambiadas")
    return cfg["choice"]


def select(df, keys):
    z = df[df.method.isin(keys)].copy()
    z["excess"] = (0.78-z.coverage).clip(lower=0)+(z.max_dev-.05).clip(lower=0)
    return z.sort_values(["excess", "interval_score", "width", "method"]).iloc[0].method


def main():
    start = time.perf_counter()
    train()
    trainset = training()
    march = base(before(read(3), "2024-04-01"), 80)
    cal = before(march, PROTOCOL["validation_from"])
    val = march[march.t >= PROTOCOL["validation_from"]].reset_index(drop=True)
    predictions = bands(cal, val, 80, **GRID, checkpoint="checkpoints/validation.pkl")
    for s in SUPPORT:
        l, _, u = historical(trainset, val, 80, s)
        predictions[f"B0_{s}"] = l, u
    df = pd.DataFrame([dict(method=key, **metrics(val.y.to_numpy(), *band, .2, val.g.to_numpy()))
                       for key, band in predictions.items()])
    print(df[["method", "coverage", "width", "interval_score", "worst", "max_dev"]].to_string(index=False))
    w, k = select(df, [f"M{i}_{j}" for i in GRID["windows"] for j in GRID["kappas"]])[1:].split("_")
    choice = dict(window=int(w), kappa=int(k), gamma=float(select(df, [f"A{g}" for g in GRID["gammas"]])[1:]),
                  support=int(select(df, [f"B0_{s}" for s in SUPPORT])[3:]))
    print(len(trainset), len(cal), len(val), choice)
    cfg = dict(protocol=PROTOCOL, inputs=digests(), choice=choice)
    if LOCK.exists():
        if cfg != load(LOCK):
            raise ValueError("La selección no reproduce la configuración congelada")
        print("Selección reproducida")
        return
    csv("validation", df)
    lines = [f"{r.method.replace('_','-')} & {r.coverage:.4f} & {r.width:.2f} & "
             f"{r.interval_score:.2f} & {r.max_dev:.4f}"+r" \\" for r in df.itertuples()]
    atomic("paper/tables/validation.tex", lambda p: p.write_text("\n".join(lines)+"\n", "utf8"))
    save(LOCK, cfg)
    assert verify_lock() == choice
    save("results/validation.json", stamp("fit", start, id="V2026", train=len(trainset),
          calibration=len(cal), evaluation=len(val), status="verified", config_sha256=sha(LOCK)))


if __name__ == "__main__":
    main()
