"""
Collect Grouped Values into Array

Category: aggregations
Tags: groupby, collect_list, array
Status: collected

Aggregates grouped rows back into an array column using collect_list.
"""

collected = episodes.groupby("id").agg(
    F.collect_list("episodes").alias("episodes")
)
