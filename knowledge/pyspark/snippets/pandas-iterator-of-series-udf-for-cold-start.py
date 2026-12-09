"""
Pandas Iterator of Series UDF for Cold Start

Category: performance
Tags: pandas-udf, iterator, cold-start
Status: collected

Processes batched Series using an Iterator to amortize expensive initialization costs.
"""

from typing import Iterator
import pandas as pd
import pyspark.sql.functions as F
import pyspark.sql.types as T

@F.pandas_udf(T.DoubleType())
def f_to_c_iter(degrees_iter: Iterator[pd.Series]) -> Iterator[pd.Series]:
    for degrees in degrees_iter:
        yield (degrees - 32) * 5 / 9
