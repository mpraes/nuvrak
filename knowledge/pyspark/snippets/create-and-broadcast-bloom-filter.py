"""
Create and Broadcast Bloom Filter

Category: joins
Tags: rdd, bloom-filter, broadcast, optimization
Status: collected

Builds a BloomFilter from a smaller dataset and broadcasts it to all Spark worker nodes.
"""

from bloom_filter import BloomFilter

the_bloom_filter = BloomFilter(max_elements=100000, error_rate=0.01)
for key in small_keys:
    the_bloom_filter.add(key)

broadcasted_bloom_filter = spark.sparkContext.broadcast(the_bloom_filter)
