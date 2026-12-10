"""
Structured Streaming Kafka JSON to Parquet

Category: dataframe
Tags: structured-streaming, kafka, from_json, parquet
Status: collected

Parses JSON Kafka events with an explicit schema and writes to Parquet with checkpointing.
"""

from pyspark.sql.functions import col, from_json, to_date
from pyspark.sql.types import StringType

retail_df = (
    kafka_df.select(from_json(col("value").cast(StringType()), eventSchema).alias("message"), col("timestamp").alias("EventTime"))
    .select("message.*", "EventTime")
)
(
    retail_df.withColumn("EventDate", to_date(retail_df.EventTime))
    .writeStream.format("parquet")
    .outputMode("append")
    .trigger(once=True)
    .option("checkpointLocation", "/tmp/data-lake/retail_events.parquet/_checkpoint")
    .start("/tmp/data-lake/retail_events.parquet")
)
