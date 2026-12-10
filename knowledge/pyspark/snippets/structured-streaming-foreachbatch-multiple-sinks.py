"""
Structured Streaming foreachBatch Multiple Sinks

Category: performance
Tags: learning-spark, structured-streaming, foreachBatch, persist
Status: collected

Persists a streaming micro-batch DataFrame before writing to multiple sinks to avoid recomputation.
"""

def write_counts_to_multiple_locations(updated_counts_df, batch_id):
    updated_counts_df.persist()
    updated_counts_df.write.format("parquet").save("/tmp/sink1")
    updated_counts_df.write.format("parquet").save("/tmp/sink2")
    updated_counts_df.unpersist()

counts.writeStream.foreachBatch(write_counts_to_multiple_locations).outputMode("update").start()
