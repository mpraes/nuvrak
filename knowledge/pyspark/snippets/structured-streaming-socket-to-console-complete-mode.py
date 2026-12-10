"""
Structured Streaming Socket to Console Complete Mode

Category: transformations
Tags: learning-spark, structured-streaming, console, complete-mode, trigger
Status: collected

Reads text lines from a TCP socket, counts words, and prints updates to the console every second.
"""

from pyspark.sql.functions import explode, split, col

lines = (spark.readStream.format("socket")
 .option("host", "localhost")
 .option("port", 9999)
 .load())
words = lines.select(explode(split(col("value"), "\\s")).alias("word"))
counts = words.groupBy("word").count()

streamingQuery = (counts.writeStream
 .format("console")
 .outputMode("complete")
 .trigger(processingTime="1 second")
 .option("checkpointLocation", checkpointDir)
 .start())
streamingQuery.awaitTermination()
