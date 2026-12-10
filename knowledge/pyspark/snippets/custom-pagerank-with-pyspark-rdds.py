"""
Custom PageRank with PySpark RDDs

Category: aggregations
Tags: rdd, pagerank, graphs, iterative
Status: collected

Computes PageRank iteratively over URL edge pairs using join, flatMap, reduceByKey, and damping factor 0.85.
"""

def create_pair(record_of_urls):
    tokens = record_of_urls.split(",")
    return (tokens[0], tokens[1])

def recalculate_rank(rank):
    return (rank * 0.85) + 0.15

def compute_contributions(urls_rank):
    urls, rank = urls_rank[1]
    num_urls = len(urls)
    for url in urls:
        yield (url, rank / num_urls)

links = records.map(create_pair).distinct().groupByKey().cache()
ranks = links.map(lambda url_neighbors: (url_neighbors[0], 1.0))
for _ in range(15):
    contributions = links.join(ranks).flatMap(compute_contributions)
    ranks = contributions.reduceByKey(lambda x, y: x + y).mapValues(recalculate_rank)
