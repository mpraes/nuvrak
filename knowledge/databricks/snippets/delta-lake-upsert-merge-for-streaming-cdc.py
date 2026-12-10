"""
Delta Lake Upsert Merge for Streaming CDC

Category: delta-lake
Tags: delta-lake, merge, upsert, cdc, foreachBatch
Status: collected

Deduplicates a streaming micro-batch and upserts changes into a Delta table.
"""

from delta.tables import DeltaTable

deltaTable = DeltaTable.forPath(spark, "/tmp/data-lake/online_retail.delta")

def upsertToDelta(microBatchOutputDF, batchId):
    (
        deltaTable.alias("a")
        .merge(
            microBatchOutputDF.dropDuplicates(["InvoiceNo", "InvoiceDate"]).alias("b"),
            "a.InvoiceNo = b.InvoiceNo and a.InvoiceDate = b.InvoiceDate",
        )
        .whenMatchedUpdateAll()
        .whenNotMatchedInsertAll()
        .execute()
    )
