"""
Higher-Order Function Reduce on Array in SQL

Category: aggregations
Tags: higher-order-functions, array, reduce, spark-sql
Status: collected

Aggregates array elements and applies a final transform expression using Spark SQL reduce().
"""

spark.sql("""
SELECT celsius,
reduce(
    celsius,
    0,
    (t, acc) -> t + acc,
    acc -> (acc div size(celsius) * 9 div 5) + 32
) AS avgFahrenheit
FROM tC
""").show()
