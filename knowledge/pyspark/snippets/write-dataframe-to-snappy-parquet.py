"""
Write DataFrame to Snappy Parquet

Category: dataframe
Tags: learning-spark, parquet, snappy, write
Status: collected

Writes a DataFrame as Snappy-compressed Parquet files in overwrite mode.
"""

(df.write.format("parquet")
 .mode("overwrite")
 .option("compression", "snappy")
 .save("/tmp/data/parquet/df_parquet"))
