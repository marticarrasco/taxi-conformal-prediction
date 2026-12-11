"""Escrituras indivisibles y huellas portables entre LF y CRLF."""
import hashlib
import json
from pathlib import Path
import time
import sys
import platform
from importlib.metadata import version


def sha(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def source():
    h = hashlib.sha256()
    for path in sorted(Path("src/taxi").glob("*.py")):
        h.update(path.name.encode() + b"\0" + path.read_text("utf8").encode())
    return h.hexdigest()


def atomic(path, write):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    write(tmp)
    tmp.replace(path)


def save(path, obj):
    data = json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False, sort_keys=True)
    atomic(path, lambda p: p.write_text(data + "\n", "utf8"))


def csv(name, df):
    atomic("results/" + name + ".csv", lambda p: df.to_csv(p, index=False, float_format="%.9g"))


def load(path):
    return json.loads(Path(path).read_text("utf8"))


def stamp(command, start, **extra):
    return dict(command="python -m taxi." + command, source=source(), seed=2026,
                seconds=round(time.perf_counter()-start, 3), python=platform.python_version(),
                versions={p: version(p) for p in ["numpy", "scipy", "pandas", "pyarrow",
                                                 "lightgbm", "sortedcontainers", "matplotlib"]},
                **extra)
