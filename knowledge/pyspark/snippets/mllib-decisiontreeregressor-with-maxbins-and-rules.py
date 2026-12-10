"""
MLlib DecisionTreeRegressor with maxBins and Rules

Category: transformations
Tags: learning-spark, mllib, decision-tree, maxBins, toDebugString
Status: collected

Configures maxBins on a DecisionTreeRegressor to handle high-cardinality categories and prints tree rules.
"""

from pyspark.ml.regression import DecisionTreeRegressor

dt = DecisionTreeRegressor(labelCol="price")
dt.setMaxBins(40)
pipelineModel = pipeline.fit(trainDF)
dtModel = pipelineModel.stages[-1]
print(dtModel.toDebugString)
