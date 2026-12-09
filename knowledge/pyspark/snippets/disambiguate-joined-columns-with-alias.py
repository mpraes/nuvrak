"""
Disambiguate Joined Columns with Alias

Category: joins
Tags: join, alias, ambiguous-columns
Status: collected

Aliases left and right DataFrames in a join to drop duplicated key columns without ambiguity.
"""

logs_and_channels = logs.alias("left").join(
    log_identifier.alias("right"),
    logs["LogServiceID"] == log_identifier["LogServiceID"],
)
logs_and_channels.drop(F.col("right.LogServiceID")).select("LogServiceID")
