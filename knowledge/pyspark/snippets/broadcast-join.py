"""
Broadcast Join

Category: joins
Tags: performance, optimization
Status: tested

Optimize joins when one DataFrame is sufficiently small
to be broadcast to the worker nodes.
"""

from pyspark.sql import functions as F

result = orders.join(
    F.broadcast(customers),
    on="customer_id",
    how="inner",
)
