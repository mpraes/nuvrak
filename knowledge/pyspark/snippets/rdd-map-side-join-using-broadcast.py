"""
RDD Map-Side Join Using Broadcast

Category: joins
Tags: rdd, broadcast, map-side-join, collectAsMap
Status: collected

Broadcasts a small lookup RDD as a dictionary to avoid shuffling during RDD joins.
"""

dept_hash_table = DEPT.collectAsMap()
hash_table_broadcasted = spark.sparkContext.broadcast(dept_hash_table)
# Inside mapper function:
# dept_lookup = hash_table_broadcasted.value
