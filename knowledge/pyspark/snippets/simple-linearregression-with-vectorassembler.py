"""
Simple LinearRegression with VectorAssembler

Category: transformations
Tags: learning-spark, mllib, VectorAssembler, LinearRegression
Status: collected

Assembles a numeric feature column into a vector and fits a LinearRegression model.
"""

from pyspark.ml.feature import VectorAssembler
from pyspark.ml.regression import LinearRegression

vecAssembler = VectorAssembler(inputCols=["bedrooms"], outputCol="features")
vecTrainDF = vecAssembler.transform(trainDF)

lr = LinearRegression(featuresCol="features", labelCol="price")
lrModel = lr.fit(vecTrainDF)
