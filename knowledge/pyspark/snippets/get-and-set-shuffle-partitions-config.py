"""
Get and Set Shuffle Partitions Config

Category: performance
Tags: learning-spark, config, shuffle-partitions, tuning
Status: collected

Reads and updates spark.sql.shuffle.partitions at runtime via SparkSession.conf.
"""

print(spark.conf.get("spark.sql.shuffle.partitions"))
spark.conf.set("spark.sql.shuffle.partitions", 5)
print(spark.conf.get("spark.sql.shuffle.partitions"))
