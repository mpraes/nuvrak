"""
Custom PageRank with Adjacency Matrix RDD

Category: aggregations
Tags: rdd, pagerank, adjacency-matrix, graphs
Status: collected

Runs PageRank over an adjacency list RDD initializing uniform ranks 1/N and propagating votes.
"""

ranks = links.map(lambda node: (node[0], 1.0 / N))
for _ in range(ITERATIONS):
    ranks = (
        links.join(ranks)
        .flatMap(lambda x: [(i, float(x[1][1]) / len(x[1][0])) for i in x[1][0]])
        .reduceByKey(lambda x, y: x + y)
    )
