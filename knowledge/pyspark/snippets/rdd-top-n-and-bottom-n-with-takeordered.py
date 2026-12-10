"""
RDD Top-N and Bottom-N with takeOrdered

Category: aggregations
Tags: rdd, top-n, takeOrdered, sorting
Status: collected

Retrieves the top or bottom N elements from a pair RDD ordered by key or value.
"""

# Top-N by value descending
top_n = rdd.takeOrdered(10, key=lambda x: -x[1])
# Bottom-N by value ascending
bottom_n = rdd.takeOrdered(10, key=lambda x: x[1])
