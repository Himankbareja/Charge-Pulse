import pandas as pd
import pytest

from abtest.analysis import analyze


def test_analyze_detects_clear_lift():
    df = pd.DataFrame({
        "variant": ["control"] * 100 + ["treatment"] * 100,
        "converted": [1] * 60 + [0] * 40 + [1] * 80 + [0] * 20,
    })

    result = analyze(df)

    assert result["n_control"] == 100
    assert result["n_treatment"] == 100
    assert result["rate_control"] == 0.6
    assert result["rate_treatment"] == 0.8
    assert result["lift"] == pytest.approx(0.2)
    assert result["significant"] is True
    assert result["recommendation"] == "Ship it"


def test_analyze_no_difference_is_not_significant():
    df = pd.DataFrame({
        "variant": ["control"] * 50 + ["treatment"] * 50,
        "converted": ([1] * 25 + [0] * 25) * 2,
    })

    result = analyze(df)

    assert result["significant"] is False
    assert result["recommendation"] == "Inconclusive — collect more data"


def test_analyze_handles_empty_variant_without_crashing():
    df = pd.DataFrame({"variant": ["treatment"], "converted": [1]})

    result = analyze(df)

    assert result["insufficient_data"] is True
    assert result["n_control"] == 0
    assert result["n_treatment"] == 1
