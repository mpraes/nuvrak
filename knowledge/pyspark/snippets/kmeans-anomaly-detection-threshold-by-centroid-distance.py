"""
KMeans Anomaly Detection Threshold by Centroid Distance

Category: transformations
Tags: kmeans, anomaly-detection, udf, euclidean-distance
Status: collected

Computes each point's Euclidean distance to its assigned KMeans centroid via UDF to find top outliers.
"""

import numpy as np
from pyspark.sql.functions import udf, col
from pyspark.sql.types import DoubleType

k_means_model = pipeline_model.stages[-1]
centroids = k_means_model.clusterCenters()
clustered = pipeline_model.transform(data)

def dist_func(cluster, vec):
    return float(np.linalg.norm(centroids[cluster] - vec))

dist = udf(dist_func, DoubleType())
threshold = (
    clustered.select("cluster", "scaledFeatureVector")
    .withColumn("dist_value", dist(col("cluster"), col("scaledFeatureVector")))
    .orderBy(col("dist_value").desc())
    .take(100)
)
