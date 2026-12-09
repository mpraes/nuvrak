"""
Union Multiple DataFrames by Common Columns

Category: transformations
Tags: union, reduce, schema-alignment
Status: collected

Finds intersecting columns across a list of DataFrames and unions them safely.
"""

from functools import reduce

common_columns = list(
    reduce(lambda x, y: x.intersection(y), [set(df.columns) for df in data])
)
full_data = reduce(
    lambda x, y: x.select(common_columns).union(y.select(common_columns)),
    data,
)
