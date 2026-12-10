"""
MLlib RandomForestRegressor Setup

Category: transformations
Tags: learning-spark, mllib, random-forest, regression
Status: collected

Initializes a RandomForestRegressor estimator with labelCol, maxBins, and seed.
"""

from pyspark.ml.regression import RandomForestRegressor

rf = RandomForestRegressor(labelCol="price", maxBins=40, seed=42)
