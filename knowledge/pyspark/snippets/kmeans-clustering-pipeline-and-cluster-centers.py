"""
KMeans Clustering Pipeline and Cluster Centers

Category: transformations
Tags: kmeans, clustering, VectorAssembler, pipeline
Status: collected

Drops non-numeric columns, assembles features, fits a KMeans pipeline, and extracts cluster centroids.
"""

from pyspark.ml.feature import VectorAssembler
from pyspark.ml.clustering import KMeans
from pyspark.ml import Pipeline

numeric_only = data.drop("protocol_type", "service", "flag").cache()
assembler = VectorAssembler().setInputCols(numeric_only.columns[:-1]).setOutputCol("featureVector")
kmeans = KMeans().setPredictionCol("cluster").setFeaturesCol("featureVector")
pipeline = Pipeline().setStages([assembler, kmeans])
pipeline_model = pipeline.fit(numeric_only)
kmeans_model = pipeline_model.stages[-1]
centroids = kmeans_model.clusterCenters()
