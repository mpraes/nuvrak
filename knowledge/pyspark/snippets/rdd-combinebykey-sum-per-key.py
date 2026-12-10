"""
RDD combineByKey Sum Per Key

Category: aggregations
Tags: rdd, combineByKey, sum, algorithms
Status: collected

Sums values per key using combineByKey with create_combiner, merge_value, and merge_combiners.
"""

sum_per_key = key_value_pairs.combineByKey(
    (lambda v: v),
    (lambda C, v: C + v),
    (lambda C1, C2: C1 + C2),
)
