"""
Parallel Per-Group Modeling with applyInPandas

Category: performance
Tags: learning-spark, pandas-udf, applyInPandas, groupBy, spark3
Status: collected

Groups a Spark DataFrame by device_id and trains an independent pandas model per group in parallel.
"""

df.groupBy("device_id").applyInPandas(build_model, schema=trainReturnSchema)
