"""
Vectorized Pandas UDF with Python Type Hints

Category: transformations
Tags: learning-spark, pandas-udf, type-hints, spark3
Status: collected

Defines a typed Series-to-Series Pandas UDF using Python type hints and LongType return.
"""

import pandas as pd
from pyspark.sql.functions import pandas_udf
from pyspark.sql.types import LongType

def cubed(a: pd.Series) -> pd.Series:
    return a * a * a

cubed_udf = pandas_udf(cubed, returnType=LongType())
