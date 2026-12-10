"""
Assign Rank Per Study with zipWithIndex

Category: transformations
Tags: rdd, ranking, sortByKey, zipWithIndex
Status: collected

Sorts scores descending in a single partition and assigns 1-based ranks via zipWithIndex().
"""

def assign_rank(swapped_rdd):
    sorted_rdd = swapped_rdd.sortByKey(False, 1)
    indexed = sorted_rdd.zipWithIndex()
    ranked = indexed.map(lambda v: (v[0][1], v[1] + 1))
    return ranked
