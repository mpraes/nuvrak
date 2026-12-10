"""
Read Parquet into DataFrame and SQL View

Category: dataframe
Tags: learning-spark, parquet, spark-sql, temp-view
Status: collected

Loads a Parquet directory into a DataFrame and creates a temporary SQL view directly over Parquet.
"""

file = "/databricks-datasets/learning-spark-v2/flights/summary-data/parquet/2010-summary.parquet/"
df = spark.read.format("parquet").load(file)

spark.sql("""
CREATE OR REPLACE TEMPORARY VIEW us_delay_flights_tbl
USING parquet
OPTIONS (path "/databricks-datasets/learning-spark-v2/flights/summary-data/parquet/2010-summary.parquet/")
""")
spark.sql("SELECT * FROM us_delay_flights_tbl").show()
