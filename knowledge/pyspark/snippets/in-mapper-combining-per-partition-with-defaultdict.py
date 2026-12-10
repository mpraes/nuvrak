"""
In-Mapper Combining Per Partition with defaultdict

Category: performance
Tags: rdd, mapPartitions, in-mapper-combiner, defaultdict
Status: collected

Aggregates character frequencies in a single dictionary per partition to minimize shuffle traffic.
"""

from collections import defaultdict

def inmapper_combiner(partition_iterator):
    hashmap = defaultdict(int)
    for record in partition_iterator:
        for word in record.lower().split():
            for c in word:
                hashmap[c] += 1
    return list(hashmap.items())

frequencies = rdd.mapPartitions(inmapper_combiner).reduceByKey(lambda a, b: a + b)
