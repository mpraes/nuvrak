"""
RDD combineByKey Mean Per Key

Category: aggregations
Tags: rdd, combineByKey, mean, monoid
Status: collected

Computes per-key averages by combining (sum, count) tuples across partitions.
"""

combined = pairs.combineByKey(
    lambda v: (v, 1),
    lambda C, v: (C[0] + v, C[1] + 1),
    lambda C1, C2: (C1[0] + C2[0], C1[1] + C2[1]),
)
averages = combined.mapValues(lambda C: C[0] / C[1])
