"""
Cogrouped Map Pandas UDF Asof Join

Category: joins
Tags: learning-spark, cogroup, applyInPandas, merge_asof, spark3
Status: collected

Co-groups two Spark DataFrames by key and applies pandas.merge_asof per group.
"""

import pandas as pd

def asof_join(left: pd.DataFrame, right: pd.DataFrame) -> pd.DataFrame:
    return pd.merge_asof(left, right, on="time", by="id")

df1.groupby("id").cogroup(
    df2.groupby("id")
).applyInPandas(asof_join, "time int, id int, v1 double, v2 string").show()
