import math
import pandas as pd
import pytest
from ms.finance import analyse, clean, divide

def test_ratios_and_growth():
    r = analyse(pd.DataFrame({"year":[2025,2024],"revenue":[120,100],"net_income":[12,10]}))
    assert r["Net margin"].iloc[1] == pytest.approx(.1)
    assert r["Revenue growth"].iloc[1] == pytest.approx(.2)

def test_missing_and_zero():
    assert math.isnan(divide(1,0))
    r = analyse(pd.DataFrame({"year":[2025],"current_assets":[10],"current_liabilities":[5]}))
    assert math.isnan(r["Quick ratio"].iloc[0])

def test_gap_year_has_no_growth():
    r = analyse(pd.DataFrame({"year":[2022,2025],"revenue":[1,2]}))
    assert r["Revenue growth"].isna().all()

@pytest.mark.parametrize("bad", [{"revenue":[1]}, {"year":[2025,2025],"revenue":[1,2]}, {"year":[2025],"revenue":["x"]}])
def test_bad_input(bad):
    with pytest.raises(ValueError):
        clean(pd.DataFrame(bad))
