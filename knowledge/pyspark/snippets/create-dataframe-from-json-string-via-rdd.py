"""
Create DataFrame from JSON String via RDD

Category: dataframe
Tags: json, rdd, parallelize
Status: collected

Reads an in-memory JSON string into a DataFrame by parallelizing it as an RDD.
"""

import json

json_str = json.dumps({"name": "Sample name", "keywords": ["PySpark", "Python", "Data"]})
df = spark.read.json(spark.sparkContext.parallelize([json_str]))
