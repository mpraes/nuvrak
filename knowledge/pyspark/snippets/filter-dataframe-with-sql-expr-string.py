"""
Filter DataFrame with SQL expr String

Category: transformations
Tags: learning-spark, expr, filter, sql
Status: collected

Filters a DataFrame using a SQL-style predicate string inside expr().
"""

from pyspark.sql.functions import expr

foo = departureDelays.filter(
    expr("origin == 'SEA' and destination == 'SFO' and date like '01010%' and delay > 0")
)
foo.createOrReplaceTempView("foo")
