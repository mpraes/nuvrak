"""
Confusion Matrix with Pivot and AUC Evaluator

Category: aggregations
Tags: mllib, evaluation, confusion-matrix, roc
Status: collected

Computes a confusion matrix using pivot() and evaluates areaUnderROC with BinaryClassificationEvaluator.
"""

from pyspark.ml.evaluation import BinaryClassificationEvaluator

results.groupby("dessert").pivot("prediction").count().show()
evaluator = BinaryClassificationEvaluator(
    labelCol="dessert", rawPredictionCol="rawPrediction", metricName="areaUnderROC"
)
auc = evaluator.evaluate(results)
