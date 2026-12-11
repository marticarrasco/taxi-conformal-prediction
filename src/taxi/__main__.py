import argparse
from pathlib import Path
import yaml


def config():
    return yaml.safe_load(Path("configs/initial.yaml").read_text("utf8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["smoke"])
    args = parser.parse_args()
    if args.step == "smoke":
        import lightgbm
        import pandas
        import pyarrow
        print(config()["dataset"]["train"], lightgbm.__version__,
              pandas.__version__, pyarrow.__version__)


if __name__ == "__main__":
    main()
