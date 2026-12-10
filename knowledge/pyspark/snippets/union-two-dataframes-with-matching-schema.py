"""
Union Two DataFrames with Matching Schema

Category: transformations
Tags: learning-spark, union, dataframe
Status: collected

Combines rows from two DataFrames with identical schemas using union().
"""

bar = departureDelays.union(foo)
bar.createOrReplaceTempView("bar")
