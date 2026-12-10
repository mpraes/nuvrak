"""
Create Temp View for Higher-Order Array Functions

Category: dataframe
Tags: learning-spark, arraytype, temp-view, higher-order-functions
Status: collected

Creates a DataFrame with an ArrayType(IntegerType) column and registers it as a temp view.
"""

from pyspark.sql.types import StructType, StructField, ArrayType, IntegerType

schema = StructType([StructField("celsius", ArrayType(IntegerType()))])
t_list = [[35, 36, 32, 30, 40, 42, 38]], [[31, 32, 34, 55, 56]]
t_c = spark.createDataFrame(t_list, schema)
t_c.createOrReplaceTempView("tC")
