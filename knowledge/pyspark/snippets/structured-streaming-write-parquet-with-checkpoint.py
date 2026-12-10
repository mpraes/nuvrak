"""
Structured Streaming Write Parquet with Checkpoint

Category: dataframe
Tags: learning-spark, structured-streaming, parquet, checkpoint
Status: collected

Writes a Structured Streaming DataFrame to a Parquet directory with exactly-once checkpointing.
"""

streamingQuery = (resultDF.writeStream
 .format("parquet")
 .option("path", outputDir)
 .option("checkpointLocation", checkpointDir)
 .start())
