"""
Custom DataFrame Transform Pattern

Category: transformations
Tags: transform, higher-order, closure
Status: collected

Creates a parameterized function compatible with DataFrame.transform() for clean method chaining.
"""

from pyspark.sql import DataFrame
import pyspark.sql.functions as F

def modulo_of(new_name: str, old_col: str, modulo_value: int):
    def _inner_func(df: DataFrame) -> DataFrame:
        return df.withColumn(new_name, F.col(old_col) % modulo_value)
    return _inner_func

df.transform(modulo_of("one_mod10", "one", 10)).show()
