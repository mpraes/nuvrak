"""
Read Pipe-Delimited CSV with Options

Category: dataframe
Tags: csv, read, inferSchema, sep
Status: collected

Reads a delimited CSV file with custom separator, header, inferred schema, and timestamp format.
"""

logs = spark.read.csv(
    "./data/broadcast_logs/BroadcastLogs_2018_Q3_M8.CSV",
    sep="|",
    header=True,
    inferSchema=True,
    timestampFormat="yyyy-MM-dd",
)
