"""
Custom RDD Natural Join via union and groupByKey

Category: joins
Tags: rdd, join, cartesian, groupByKey, algorithms
Status: collected

Tags records by source relation, unions both RDDs, groups by key, and computes Cartesian pairs.
"""

import itertools

t1_mapped = T1.map(lambda x: (x[0], ("T1", x[1])))
t2_mapped = T2.map(lambda x: (x[0], ("T2", x[1])))
grouped = t1_mapped.union(t2_mapped).groupByKey()

def cartesian_product(entry):
    key, values = entry[0], entry[1]
    list_t1 = [v for rel, v in values if rel == "T1"]
    list_t2 = [v for rel, v in values if rel == "T2"]
    if not list_t1 or not list_t2:
        return []
    return [(key, elem) for elem in itertools.product(list_t1, list_t2)]

joined = grouped.flatMap(cartesian_product)
