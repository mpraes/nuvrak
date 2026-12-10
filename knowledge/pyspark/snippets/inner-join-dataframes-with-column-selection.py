"""
Inner Join DataFrames with Column Selection

Category: joins
Tags: learning-spark, join, inner-join, select
Status: collected

Performs an inner join between flight delays and airports DataFrames and selects target columns.
"""

foo.join(
    airports,
    airports.IATA == foo.origin,
).select("City", "State", "date", "delay", "distance", "destination").show()
