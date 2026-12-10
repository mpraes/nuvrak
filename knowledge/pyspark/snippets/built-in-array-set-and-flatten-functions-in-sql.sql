/*
Built-in Array Set and Flatten Functions in SQL

Category: transformations
Tags: learning-spark, array, spark-sql, flatten, array_distinct
Status: collected

Common built-in Spark SQL array functions for deduplication, intersections, unions, and flattening.
*/

SELECT array_distinct(array(1, 2, 3, null, 3));
SELECT array_intersect(array(1, 2, 3), array(1, 3, 5));
SELECT array_union(array(1, 2, 3), array(1, 3, 5));
SELECT array_except(array(1, 2, 3), array(1, 3, 5));
SELECT flatten(array(array(1, 2), array(3, 4)));
SELECT arrays_zip(array(1, 2), array(2, 3), array(3, 4));
