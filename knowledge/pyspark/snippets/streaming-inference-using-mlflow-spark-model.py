"""
Streaming Inference Using MLflow Spark Model

Category: transformations
Tags: mlflow, structured-streaming, inference, parquet
Status: collected

Loads a logged MLflow PipelineModel and applies predictions to a Parquet streaming DataFrame.
"""

import mlflow.spark

pipelineModel = mlflow.spark.load_model(f"runs:/{run_id}/model")
schema = spark.read.parquet(repartitionedPath).schema
streamingData = spark.readStream.schema(schema).option("maxFilesPerTrigger", 1).parquet(repartitionedPath)
predictionsDF = pipelineModel.transform(streamingData)
