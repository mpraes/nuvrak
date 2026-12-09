/*
Running Total

Category: window-functions
Tags: sum, cumulative, running-total, analytics
Status: collected

Calculate cumulative sales values ordered by transaction date.
*/

SELECT
    transaction_date,
    amount,
    SUM(amount) OVER (
        ORDER BY transaction_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS running_total
FROM transactions;