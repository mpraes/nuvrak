"""
Serialize and Reload Schema as JSON

Category: dataframe
Tags: schema, json, fromJson
Status: collected

Exports a DataFrame StructType schema to JSON and reconstructs it with fromJson().
"""

import json
import pyspark.sql.types as T

other_shows_schema = T.StructType.fromJson(
    json.loads(shows_with_schema.schema.json())
)
