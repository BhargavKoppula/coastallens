import pandas as pd
import pytest

from coastallens.locations import validate_bbox
from coastallens.processing.quality import missingness_report, monthly_sst


def test_monthly_sst_aggregates_valid_records_and_counts_days():
    source = pd.DataFrame(
        {"time": ["2020-01-01", "2020-01-02", "2020-02-01", "bad"], "sst_c": [26, 28, None, 30]}
    )
    result = monthly_sst(source)
    assert result.to_dict("records") == [{"month": "2020-01", "sst_mean_c": 27.0, "valid_days": 2}]


def test_monthly_sst_rejects_missing_fields():
    with pytest.raises(ValueError):
        monthly_sst(pd.DataFrame({"sst_c": [25]}))


def test_missingness_report_does_not_fill_values():
    result = missingness_report(pd.DataFrame({"sst_c": [1.0, None], "err": [None, None]}))
    assert result["missing_count"].tolist() == [1, 2]
    assert result["missing_percent"].tolist() == [50.0, 100.0]


def test_bbox_validation():
    validate_bbox(5, 25, 75, 100)
    with pytest.raises(ValueError):
        validate_bbox(25, 5, 75, 100)
