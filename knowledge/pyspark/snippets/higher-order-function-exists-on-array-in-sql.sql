/*
Higher-Order Function exists on Array in SQL

Category: transformations
Tags: learning-spark, higher-order-functions, array, exists, spark-sql
Status: collected

Checks whether any element in an array column satisfies a boolean predicate.
*/

SELECT celsius,
       exists(celsius, t -> t = 38) AS threshold
FROM tC;
