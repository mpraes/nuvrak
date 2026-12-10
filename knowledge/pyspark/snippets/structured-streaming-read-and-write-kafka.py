"""
Structured Streaming Read and Write Kafka

Category: transformations
Tags: learning-spark, structured-streaming, kafka, update-mode
Status: collected

Reads a Kafka topic stream and writes updated word counts back to another Kafka topic.
"""

input_df = (
    spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "host1:port1,host2:port2")
    .option("subscribe", "events")
    .load()
)
streaming_query = (
    counts.selectExpr("cast(word as string) as key", "cast(count as string) as value")
    .writeStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "host1:port1,host2:port2")
    .option("topic", "wordCounts")
    .outputMode("update")
    .option("checkpointLocation", checkpoint_dir)
    .start()
)
