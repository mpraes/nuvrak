"""
Build Nested Struct Column

Category: transformations
Tags: struct, lit, hierarchy
Status: collected

Combines multiple columns and literals into a single StructType column.
"""

struct_ex = shows.select(
    F.struct(
        F.col("status"), F.col("weight"), F.lit(True).alias("has_watched")
    ).alias("info")
)
