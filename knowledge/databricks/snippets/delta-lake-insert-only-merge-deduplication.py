"""
Delta Lake Insert-Only Merge Deduplication

Category: delta-lake
Tags: learning-spark, delta-lake, merge, deduplication
Status: collected

Backfills historical records into a Delta table using whenNotMatchedInsertAll without overwriting existing rows.
"""

(
    deltaTable.alias("t")
    .merge(historicalUpdates.alias("s"), "t.loan_id = s.loan_id")
    .whenNotMatchedInsertAll()
    .execute()
)
