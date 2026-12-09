/*
Rank

Category: window-functions
Tags: ranking, dense-rank, partition-by, analytics
Status: collected

Calculate ranking values within partitions using SQL window functions,
allowing records to be ranked according to specified ordering criteria.
*/

SELECT
    employee_id,
    employee_name,
    department,
    salary,
    DENSE_RANK() OVER (
        PARTITION BY department
        ORDER BY salary DESC
    ) AS salary_rank
FROM employees;