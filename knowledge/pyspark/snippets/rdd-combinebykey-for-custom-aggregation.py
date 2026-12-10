"""
RDD combineByKey for Custom Aggregation

Category: aggregations
Tags: rdd, combineByKey, combiner, average
Status: collected

Computes per-key averages using combineByKey with createCombiner, mergeValue, and mergeCombiners.
"""

avg_per_city = cities_rdd.combineByKey(
    lambda v: (v, 1),
    lambda C, v: (C[0] + v, C[1] + 1),
    lambda C1, C2: (C1[0] + C2[0], C1[1] + C2[1]),
).mapValues(lambda v: v[0] / v[1])
