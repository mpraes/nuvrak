"""
Structured Streaming Socket Word Count

Category: transformations
Tags: structured-streaming, socket, wordcount
Status: collected

Reads text lines from a TCP socket and computes running word counts with Structured Streaming.
"""

from pyspark.sql.functions import explode, split

lines = spark.readStream.format("socket").option("host", "localhost").option("port", 9999).load()
words = lines.select(explode(split(lines.value, " ")).alias("word"))
word_counts = words.groupBy("word").count()
