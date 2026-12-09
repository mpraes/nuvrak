"""
Pandas Series to Series UDF

Category: transformations
Tags: pandas-udf, vectorized, series
Status: collected

Defines a vectorized Scalar Pandas UDF to transform Fahrenheit to Celsius.
"""

import pandas as pd
import pyspark.sql.functions as F
import pyspark.sql.types as T

@F.pandas_udf(T.DoubleType())
def f_to_c(degrees: pd.Series) -> pd.Series:
    return (degrees - 32) * 5 / 9
