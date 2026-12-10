"""
RDD aggregateByKey with Zero Value

Category: aggregations
Tags: rdd, aggregateByKey, monoid
Status: collected

Aggregates pair RDD values using an explicit neutral zero value across partitions.
"""

def seq_func(C, V):
    return (C[0] + V, C[1] + 1)

def comb_func(C1, C2):
    return (C1[0] + C2[0], C1[1] + C2[1])

sum_count = ratings.aggregateByKey((0.0, 0), seq_func, comb_func)
