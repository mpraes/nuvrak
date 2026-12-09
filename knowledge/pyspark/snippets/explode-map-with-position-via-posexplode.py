"""
Explode Map with Position via posexplode

Category: transformations
Tags: map, posexplode, json
Status: collected

Explodes a MapType column into separate position, key, and value columns.
"""

episode_name_id = episode_name_id.select(
    F.posexplode("name_id").alias("position", "id", "name")
)
