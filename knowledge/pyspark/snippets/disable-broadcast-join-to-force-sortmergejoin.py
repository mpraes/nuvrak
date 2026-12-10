"""
Disable Broadcast Join to Force SortMergeJoin

Category: performance
Tags: broadcast, join, sort-merge-join, config
Status: collected

Sets autoBroadcastJoinThreshold to -1 so Spark uses Shuffle Sort Merge Join.
"""

spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "-1")
