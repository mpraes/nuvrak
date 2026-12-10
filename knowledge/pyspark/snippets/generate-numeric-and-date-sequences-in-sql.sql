/*
Generate Numeric and Date Sequences in SQL

Category: transformations
Tags: learning-spark, sequence, array, dates, spark-sql
Status: collected

Generates inclusive arrays of numbers or dates with a custom interval using sequence().
*/

SELECT sequence(1, 5);
SELECT sequence(to_date('2018-01-01'), to_date('2018-03-01'), interval 1 month);
