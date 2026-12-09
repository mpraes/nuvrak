"""
Typed Python UDF with Decorator

Category: transformations
Tags: udf, typing, decorator
Status: collected

Promotes a type-annotated Python function to a PySpark UDF using the @F.udf decorator.
"""

from typing import Optional, Tuple
import pyspark.sql.functions as F
import pyspark.sql.types as T

@F.udf(T.DoubleType())
def fraction_to_float(frac: Tuple[int, int]) -> Optional[float]:
    num, denom = frac
    if denom:
        return num / denom
    return None
