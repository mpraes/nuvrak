"""
Delta Lake Streaming Append with ProcessingTime Trigger

Category: delta-lake
Tags: learning-spark, delta-lake, structured-streaming, trigger
Status: collected

Appends a Structured Streaming DataFrame into a Delta Lake table every 10 seconds with checkpointing.
"""

streaming_query = (
    newLoanStreamDF.writeStream
    .format("delta")
    .option("checkpointLocation", checkpointDir)
    .trigger(processingTime="10 seconds")
    .start(deltaPath)
)
