"""
Track PySpark MLlib Pipeline Run with MLflow

Category: workflows
Tags: mlflow, mllib, tracking, log_model
Status: collected

Logs hyperparameters, fitted Spark PipelineModel, and evaluation metrics to MLflow.
"""

import mlflow
import mlflow.spark

with mlflow.start_run(run_name="random-forest") as run:
    mlflow.log_param("num_trees", rf.getNumTrees())
    mlflow.log_param("max_depth", rf.getMaxDepth())
    pipelineModel = pipeline.fit(trainDF)
    mlflow.spark.log_model(pipelineModel, "model")
    predDF = pipelineModel.transform(testDF)
    rmse = regressionEvaluator.setMetricName("rmse").evaluate(predDF)
    mlflow.log_metric("rmse", rmse)
