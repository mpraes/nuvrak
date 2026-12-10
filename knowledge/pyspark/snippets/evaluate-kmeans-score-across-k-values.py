"""
Evaluate KMeans Score Across K Values

Category: aggregations
Tags: kmeans, ClusteringEvaluator, hyperparameters, elbow
Status: collected

Evaluates KMeans clustering quality for a given k using ClusteringEvaluator with custom maxIter and tol.
"""

from pyspark.ml.feature import VectorAssembler
from pyspark.ml.clustering import KMeans
from pyspark.ml.evaluation import ClusteringEvaluator
from pyspark.ml import Pipeline
from random import randint

def clustering_score(input_data, k):
    input_numeric_only = input_data.drop("protocol_type", "service", "flag")
    assembler = VectorAssembler().setInputCols(input_numeric_only.columns[:-1]).setOutputCol("featureVector")
    kmeans = KMeans().setSeed(randint(100, 100000)).setK(k).setMaxIter(40).setTol(1.0e-5).setPredictionCol("cluster").setFeaturesCol("featureVector")
    pipeline = Pipeline().setStages([assembler, kmeans])
    pipeline_model = pipeline.fit(input_numeric_only)
    evaluator = ClusteringEvaluator(predictionCol="cluster", featuresCol="featureVector")
    predictions = pipeline_model.transform(input_numeric_only)
    return evaluator.evaluate(predictions)
