from taxi.__main__ import config


def test_chronology():
    d = config()["dataset"]
    months = [*d["train"], *d["validation"], *d["calibration"], *d["test"]]
    assert months == sorted(set(months))
    assert d["label_available"] == "strictly_before_prediction"
