"""
Register Python UDF for Spark SQL

Category: transformations
Tags: udf, spark-sql, register
Status: collected

Registers a typed Python function in Spark SQL session catalog and queries it.
"""

from pyspark.sql.types import LongType

def cubed(s):
    return s * s * s

spark.udf.register("cubed", cubed, LongType())
spark.range(1, 9).createOrReplaceTempView("udf_test")
spark.sql("SELECT id, cubed(id) AS id_cubed FROM udf_test").show()
