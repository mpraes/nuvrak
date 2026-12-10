"""
Select and Filter with Negation

Category: transformations
Tags: learning-spark, select, where, filter
Status: collected

Selects specific columns and filters out rows matching a string value.
"""

from pyspark.sql.functions import col

few_fire_df = (
    fire_df.select("IncidentNumber", "AvailableDtTm", "CallType")
    .where(col("CallType") != "Medical Incident")
)
few_fire_df.show(5, truncate=False)
