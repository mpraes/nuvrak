"""
Delta Lake History and Time Travel

Category: delta-lake
Tags: delta-lake, time-travel, history, versioning
Status: collected

Audits Delta table commit history and queries historical snapshots by timestamp or version.
"""

deltaTable.history(3).select("version", "timestamp", "operation", "operationParameters").show(truncate=False)

df_ts = spark.read.format("delta").option("timestampAsOf", "2020-01-01").load(deltaPath)
df_ver = spark.read.format("delta").option("versionAsOf", "4").load(deltaPath)
