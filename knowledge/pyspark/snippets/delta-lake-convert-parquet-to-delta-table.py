"""
Delta Lake Convert Parquet to Delta Table

Category: dataframe
Tags: learning-spark, delta-lake, parquet, temp-view
Status: collected

Reads a Parquet dataset, writes it in Delta Lake format, and exposes it as a SQL temp view.
"""

sourcePath = "/databricks-datasets/learning-spark-v2/loans/loan-risks.snappy.parquet"
deltaPath = "/tmp/loans_delta"

spark.read.format("parquet").load(sourcePath).write.format("delta").save(deltaPath)
spark.read.format("delta").load(deltaPath).createOrReplaceTempView("loans_delta")
spark.sql("SELECT count(*) FROM loans_delta").show()
