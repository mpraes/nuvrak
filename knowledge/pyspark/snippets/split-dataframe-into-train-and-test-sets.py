"""
Split DataFrame into Train and Test Sets

Category: dataframe
Tags: learning-spark, mllib, randomSplit, train-test
Status: collected

Splits a Parquet dataset into 80/20 training and test DataFrames using a fixed random seed.
"""

airbnbDF = spark.read.parquet("/databricks-datasets/learning-spark-v2/sf-airbnb/sf-airbnb-clean.parquet")
trainDF, testDF = airbnbDF.randomSplit([0.8, 0.2], seed=42)
print(f"Train: {trainDF.count()}, Test: {testDF.count()}")
