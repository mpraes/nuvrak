"""
RDD combineByKey Collect Values to List

Category: aggregations
Tags: rdd, combineByKey, list, aggregation
Status: collected

Aggregates pair RDD values into lists per key using in-place list append and extend.
"""

def to_list(a):
    return [a]

def append(a, b):
    a.append(b)
    return a

def extend(a, b):
    a.extend(b)
    return a

grouped_lists = pair_rdd.combineByKey(to_list, append, extend)
