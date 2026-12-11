"""Muestreo por índice físico previo a toda consulta de duraciones."""
from datetime import datetime, timezone
from pathlib import Path
import shutil
import sys
import time
import urllib.request
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from .io import atomic, sha, save, load, stamp

HOST = "https://d37ci6vzurychx.cloudfront.net/"
COLS = ["tpep_pickup_datetime", "tpep_dropoff_datetime", "PULocationID", "DOLocationID"]
FEATURES = ["o", "d", "hour", "minute", "dow"]
N = 50000


def fetch(key):
    path = Path("data/raw") / Path(key).name

    def download(tmp):
        with urllib.request.urlopen(HOST+key, timeout=90) as r, tmp.open("wb") as f:
            shutil.copyfileobj(r, f)
            if r.headers.get("Content-Length"):
                assert f.tell() == int(r.headers["Content-Length"])
    if not path.exists():
        atomic(path, download)
    return path, dict(url=HOST+key, bytes=path.stat().st_size, sha256=sha(path),
                      downloaded_utc=datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat())


def indices(n, month, size=N):
    return np.sort(np.random.default_rng([2026, month]).choice(n, min(n, size), replace=False))


def sample(file, month):
    for i, col in enumerate(COLS):
        dtype = file.schema_arrow.field(col).type
        if i < 2:
            assert pa.types.is_timestamp(dtype) and dtype.tz is None
        else:
            assert pa.types.is_integer(dtype)
    ids = indices(file.metadata.num_rows, month)
    chunks = []
    pos = 0
    for b in file.iter_batches(batch_size=65536, columns=COLS, use_threads=False):
        stop = pos+b.num_rows
        local = ids[np.searchsorted(ids, pos):np.searchsorted(ids, stop)]-pos
        if len(local):
            chunks.append(b.take(local).to_pandas())
        pos = stop
    x = pd.concat(chunks, ignore_index=True)
    x.columns = ["t", "end", "o", "d"]
    x["id"] = month*10**9+ids
    return x


def clean(x, month, zones):
    counts = dict(sample=len(x))
    start = pd.Timestamp(2024, month, 1)
    stop = start + pd.DateOffset(months=1)
    for name, valid in [
        ("time", lambda z: z.t.notna() & z.end.notna()),
        ("month", lambda z: (z.t >= start) & (z.t < stop)),
        ("positive", lambda z: z.end > z.t),
        ("zones", lambda z: z.o.isin(zones) & z.d.isin(zones)),
        ("dst", lambda z: (z.end < pd.Timestamp("2024-03-10 02:00")) |
                          (z.t >= pd.Timestamp("2024-03-10 03:00"))),
    ]:
        mask = valid(x)
        counts[name] = int((~mask).sum())
        x = x.loc[mask].copy()
    x = x.sort_values(["t", "id"]).reset_index(drop=True)
    x["y"] = (x.end-x.t).dt.total_seconds()/60
    x[["o", "d"]] = x[["o", "d"]].astype("int32")
    x["hour"], x["minute"], x["dow"] = x.t.dt.hour, x.t.dt.minute, x.t.dt.day_of_week
    x["slot"] = x.hour//3
    x["g"] = np.where(x.dow >= 5, 2, np.where(x.hour.isin([7, 8, 9, 16, 17, 18]), 0, 1))
    counts.update(valid=len(x), over180=int((x.y > 180).sum()),
                  repeated=int(x.duplicated(["o", "d", "t", "end"]).sum()))
    assert x.id.is_unique and x.t.is_monotonic_increasing and (x.y > 0).all()
    return x, counts


def before(df, cutoff):
    return df[df.end < pd.Timestamp(cutoff)].copy()


def features(x):
    return x[FEATURES].copy()


def zones_table():
    path, info = fetch("misc/taxi_zone_lookup.csv")
    z = pd.read_csv(path, keep_default_na=False).set_index("LocationID")
    assert z.index.is_unique and z.loc[264, "Borough"] == "Unknown"
    info["schema"] = z.reset_index().columns.tolist()
    return z[~z.Borough.isin(["Unknown", "N/A", ""])].Borough.to_dict(), info


def build(month):
    start = time.perf_counter()
    if month not in range(1, 7):
        raise ValueError(month)
    if month >= 4:
        from .fit import verify_lock
        verify_lock()
    dst = Path(f"data/processed/{month}.parquet")
    meta = Path(f"results/data{month}.json")
    old = load(meta) if meta.exists() else None
    if dst.exists() and old:
        assert old["processed"] == sha(dst)
        return
    zones, lookup = zones_table()
    path, info = fetch(f"trip-data/yellow_tripdata_2024-{month:02}.parquet")
    if old:
        assert old["file"]["sha256"] == info["sha256"]
        assert old["lookup"]["sha256"] == lookup["sha256"]
    file = pq.ParquetFile(path)
    info.update(rows=file.metadata.num_rows, schema=str(file.schema_arrow))
    x, flow = clean(sample(file, month), month, zones)
    assert x.hour.nunique() == 24 and x.t.dt.day.nunique() == x.t.dt.days_in_month.iloc[0]
    atomic(dst, lambda p: x.to_parquet(p, index=False))
    pd.testing.assert_frame_equal(x, pd.read_parquet(dst))
    record = stamp(f"data {month}", start, file=info, lookup=lookup, flow=flow,
                   processed=sha(dst), hourly=x.hour.value_counts().sort_index().tolist(),
                   month=month, status="verified")
    if old:
        assert old["processed"] == record["processed"]
    else:
        save(meta, record)
    print(month, flow, record["seconds"])


def read(*months):
    frames = []
    for m in months:
        path = f"data/processed/{m}.parquet"
        assert sha(path) == load(f"results/data{m}.json")["processed"]
        frames.append(pd.read_parquet(path))
    x = pd.concat(frames, ignore_index=True)
    assert x.t.is_monotonic_increasing and x.id.is_unique
    return x


if __name__ == "__main__":
    build(int(sys.argv[1]))
