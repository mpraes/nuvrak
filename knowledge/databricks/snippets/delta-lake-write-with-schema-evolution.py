"""
Delta Lake Write with Schema Evolution

Category: delta-lake
Tags: delta-lake, mergeSchema, schema-evolution
Status: collected

Appends a DataFrame with new columns to an existing Delta table using mergeSchema.
"""

from pyspark.sql.functions import lit

df1 = spark.range(3)
df1.write.format("delta").mode("overwrite").save("/tmp/delta/customer")

df2 = spark.range(2).withColumn("customer_id", lit(2))
df2.write.format("delta").option("mergeSchema", True).mode("append").save("/tmp/delta/customer")
