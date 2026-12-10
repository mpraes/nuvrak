"""
Optimize SortMergeJoin with Bucketing Tables

Category: joins
Tags: learning-spark, bucketBy, sort-merge-join, parquet, performance
Status: collected

Pre-sorts and buckets two large tables by join key into Parquet tables to eliminate Shuffle Exchange.
"""

from pyspark.sql.functions import asc

usersDF.orderBy(asc("uid")).write.format("parquet").bucketBy(8, "uid").mode("overwrite").saveAsTable("UsersTbl")
ordersDF.orderBy(asc("users_id")).write.format("parquet").bucketBy(8, "users_id").mode("overwrite").saveAsTable("OrdersTbl")

spark.sql("CACHE TABLE UsersTbl")
spark.sql("CACHE TABLE OrdersTbl")

ordersBucketDF = spark.table("OrdersTbl")
usersBucketDF = spark.table("UsersTbl")
join_df = ordersBucketDF.join(usersBucketDF, ordersBucketDF["users_id"] == usersBucketDF["uid"])
