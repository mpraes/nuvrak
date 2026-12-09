"""
Create Map Column from Two Arrays

Category: transformations
Tags: map, array, map_from_arrays
Status: collected

Builds a MapType column by combining two array columns for keys and values.
"""

shows_map = shows_map.select(
    F.map_from_arrays("keys", "values").alias("mapped")
)
