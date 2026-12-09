"""
Extract Fields from Array of Structs

Category: transformations
Tags: struct, array, explode, json
Status: collected

Drills into an array of structs to extract a nested field and explodes it into rows.
"""

episodes_name = shows_clean.select(F.col("episodes.name"))
episodes_name.select(F.explode("name").alias("name")).show(3, False)
