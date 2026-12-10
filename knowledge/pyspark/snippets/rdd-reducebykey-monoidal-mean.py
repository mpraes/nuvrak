"""
RDD reduceByKey Monoidal Mean

Category: aggregations
Tags: rdd, reduceByKey, monoid, mapValues
Status: collected

Calculates per-key averages scalably using mapValues and reduceByKey instead of groupByKey.
"""

totals_by_age = (
    pairs.mapValues(lambda x: (x, 1))
    .reduceByKey(lambda x, y: (x[0] + y[0], x[1] + y[1]))
    .mapValues(lambda v: v[0] / float(v[1]))
)
