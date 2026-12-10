"""
Evaluate Regression Model with RMSE

Category: aggregations
Tags: mllib, evaluation, rmse, RegressionEvaluator
Status: collected

Evaluates regression predictions using RegressionEvaluator with the RMSE metric.
"""

from pyspark.ml.evaluation import RegressionEvaluator

regressionEvaluator = RegressionEvaluator(predictionCol="prediction", labelCol="price", metricName="rmse")
rmse = regressionEvaluator.evaluate(predDF)
print(f"RMSE is {rmse:.1f}")
