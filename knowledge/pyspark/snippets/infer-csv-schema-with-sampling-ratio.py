"""
Infer CSV Schema with Sampling Ratio

Category: dataframe
Tags: learning-spark, csv, samplingRatio, schema
Status: collected

Infers a CSV schema from a small fraction of rows to reduce read overhead on large files.
"""

sample_df = (
    spark.read
    .option("samplingRatio", 0.001)
    .option("header", True)
    .csv("/databricks-datasets/learning-spark-v2/sf-fire/sf-fire-calls.csv")
)
