"""
Set Partitions with repartition and range

Category: performance
Tags: learning-spark, partitions, repartition, range, getNumPartitions
Status: collected

Sets explicit partition counts when reading text files or generating integer ranges in memory.
"""

log_df = spark.read.text("path_to_large_text_file").repartition(8)
print(log_df.rdd.getNumPartitions())

df = spark.range(0, 10000, 1, 8)
print(df.rdd.getNumPartitions())
