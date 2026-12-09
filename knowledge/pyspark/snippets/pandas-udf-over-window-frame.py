"""
Pandas UDF Over Window Frame

Category: window-functions
Tags: window, pandas-udf, median
Status: collected

Applies a Group Aggregate Pandas UDF (Series to Scalar) over a PySpark Window frame.
"""

import pandas as pd
import pyspark.sql.functions as F
from pyspark.sql.window import Window

@F.pandas_udf("double")
def median(vals: pd.Series) -> float:
    return vals.median()

gsod_light.withColumn(
    "median_temp", median("temp").over(Window.partitionBy("year"))
).show()
