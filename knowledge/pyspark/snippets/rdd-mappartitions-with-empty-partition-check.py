"""
RDD mapPartitions with Empty Partition Check

Category: performance
Tags: rdd, mapPartitions, empty-partitions
Status: collected

Processes RDD partitions in bulk while safely filtering out empty partitions.
"""

source_rdd = spark.sparkContext.parallelize(integers, 4)
min_max_count_rdd = source_rdd.mapPartitions(find_min_max_count_revised)
min_max_count_rdd_filtered = min_max_count_rdd.filter(lambda x: x is not None)
final_triplet = min_max_count_rdd_filtered.reduce(
    lambda x, y: (min(x[0], y[0]), max(x[1], y[1]), x[2] + y[2])
)
