"""
Compute Rank Product Across Studies with combineByKey

Category: aggregations
Tags: rdd, combineByKey, rank-product, algorithms
Status: collected

Unions ranked RDDs from multiple studies and computes the rank product per key using combineByKey.
"""

def compute_rank_products(ranks):
    union_rdd = spark.sparkContext.union(ranks)
    combined_by_gene = union_rdd.combineByKey(
        lambda v: (v, 1),
        lambda C, v: (C[0] * v, C[1] + 1),
        lambda C, D: (C[0] * D[0], C[1] + D[1]),
    )
    rank_products = combined_by_gene.mapValues(
        lambda v: (pow(float(v[0]), 1.0 / float(v[1])), v[1])
    )
    return rank_products
