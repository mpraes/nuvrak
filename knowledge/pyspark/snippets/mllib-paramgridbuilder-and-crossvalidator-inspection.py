"""
MLlib ParamGridBuilder and CrossValidator Inspection

Category: transformations
Tags: learning-spark, mllib, param-grid, cross-validator, tuning
Status: collected

Builds a hyperparameter grid for RandomForest, runs 3-fold CrossValidator, and inspects avgMetrics.
"""

from pyspark.ml.tuning import ParamGridBuilder, CrossValidator
from pyspark.ml.evaluation import RegressionEvaluator

paramGrid = (ParamGridBuilder()
 .addGrid(rf.maxDepth, [2, 4, 6])
 .addGrid(rf.numTrees, [10, 100])
 .build())
evaluator = RegressionEvaluator(labelCol="price", predictionCol="prediction", metricName="rmse")
cv = CrossValidator(estimator=pipeline, evaluator=evaluator, estimatorParamMaps=paramGrid, numFolds=3, seed=42)
cvModel = cv.fit(trainDF)
list(zip(cvModel.getEstimatorParamMaps(), cvModel.avgMetrics))
