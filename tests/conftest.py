import pytest

from retail_decisionops.data.m5 import load_m5
from retail_decisionops.data.synthetic import write_m5_like


@pytest.fixture(scope="session")
def synthetic_panel(tmp_path_factory):
    raw = tmp_path_factory.mktemp("m5")
    write_m5_like(raw, n_items=8, n_days=420, seed=1)
    cfg = {"raw_dir": str(raw), "processed_dir": str(raw / "processed"),
           "files": {"sales": "sales_train_evaluation.csv", "calendar": "calendar.csv",
                     "prices": "sell_prices.csv"},
           "subset": {}, "trim_leading_zeros": True}
    return load_m5(cfg), cfg
