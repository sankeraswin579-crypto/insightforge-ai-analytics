import pandas as pd
from app.services.data_service import profile_dataframe, chart_data

def test_profile_counts_and_missing():
    df = pd.DataFrame({"revenue":[10,20,None], "region":["East","West","East"]})
    result = profile_dataframe(df)
    assert result["row_count"] == 3
    assert result["column_count"] == 2
    assert result["missing_values"]["revenue"] == 1
    assert result["numeric_stats"]["revenue"]["mean"] == 15.0

def test_chart_data():
    df = pd.DataFrame({"amount":[1,2,3,4], "team":["A","A","B","B"]})
    result = chart_data(df)
    assert result["numeric_column"] == "amount"
    assert len(result["distribution"]) > 0
    assert len(result["category_breakdown"]) == 2
