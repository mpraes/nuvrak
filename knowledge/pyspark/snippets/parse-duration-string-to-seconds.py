"""
Parse Duration String to Seconds

Category: transformations
Tags: substr, cast, withColumn, strings
Status: collected

Extracts hours, minutes, and seconds from an HH:MM:SS string column and computes total seconds.
"""

logs = logs.withColumn(
    "Duration_seconds",
    (
        F.col("Duration").substr(1, 2).cast("int") * 60 * 60
        + F.col("Duration").substr(4, 2).cast("int") * 60
        + F.col("Duration").substr(7, 2).cast("int")
    ),
)
