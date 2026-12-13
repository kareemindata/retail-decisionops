from pathlib import Path

import pandas as pd
import pytest

from retail_decisionops.data.m5 import load_m5, read_processed, write_processed
from retail_decisionops.data.schema import DAILY_DEMAND, SchemaError, check_panel_complete, validate


def test_loader_produces_valid_complete_panel(synthetic_panel):
    df, _ = synthetic_panel
    validate(df, DAILY_DEMAND)
    check_panel_complete(df)
    assert df["sku_id"].nunique() == 8
    assert df["sell_price"].notna().all()


def test_leading_zeros_trimmed(synthetic_panel):
    df, _ = synthetic_panel
    first = df.sort_values("date").groupby("sku_id")["units_sold"].first()
    assert (first > 0).all()


def test_loader_is_reproducible(synthetic_panel):
    df, cfg = synthetic_panel
    pd.testing.assert_frame_equal(df, load_m5(cfg))


def test_processed_roundtrip_and_manifest(synthetic_panel, tmp_path):
    df, cfg = synthetic_panel
    cfg = {**cfg, "processed_dir": str(tmp_path)}
    write_processed(df, cfg)
    back = read_processed(cfg)
    assert len(back) == len(df)
    assert (tmp_path / "manifest.json").exists()


def test_schema_rejects_bad_tables(synthetic_panel):
    df, _ = synthetic_panel
    with pytest.raises(SchemaError):
        validate(df.drop(columns="units_sold"), DAILY_DEMAND)
    with pytest.raises(SchemaError):
        validate(pd.concat([df, df.head(1)]), DAILY_DEMAND)
    bad = df.copy()
    bad.loc[bad.index[0], "units_sold"] = -1
    with pytest.raises(SchemaError):
        validate(bad, DAILY_DEMAND)


def test_gap_detection(synthetic_panel):
    df, _ = synthetic_panel
    with pytest.raises(SchemaError):
        check_panel_complete(df.drop(index=df.index[5]))


def test_load_m5_without_id_and_day_columns(synthetic_panel, tmp_path):
    """Some redistributed copies of M5 drop `id` (sales) and `d` (calendar); the panel must not change."""
    import shutil

    df, cfg = synthetic_panel
    raw = Path(cfg["raw_dir"])
    stripped = tmp_path / "raw"
    stripped.mkdir()
    sales = pd.read_csv(raw / cfg["files"]["sales"]).drop(columns=["id"])
    sales.to_csv(stripped / cfg["files"]["sales"], index=False)
    cal = pd.read_csv(raw / cfg["files"]["calendar"]).drop(columns=["d"])
    cal.to_csv(stripped / cfg["files"]["calendar"], index=False)
    shutil.copy(raw / cfg["files"]["prices"], stripped / cfg["files"]["prices"])
    out = load_m5({**cfg, "raw_dir": str(stripped)})
    pd.testing.assert_frame_equal(out.reset_index(drop=True), df.reset_index(drop=True))
