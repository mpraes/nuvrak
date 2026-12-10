/*
Higher-Order Function transform on Array in SQL

Category: transformations
Tags: learning-spark, higher-order-functions, array, transform, spark-sql
Status: collected

Applies a lambda transformation to every element of an array column without exploding.
*/

SELECT celsius,
       transform(celsius, t -> ((t * 9) div 5) + 32) AS fahrenheit
FROM tC;
