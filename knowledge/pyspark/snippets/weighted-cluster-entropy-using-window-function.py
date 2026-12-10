"""
Weighted Cluster Entropy Using Window Function

Category: window-functions
Tags: kmeans, entropy, window, evaluation, anomaly-detection
Status: collected

Computes weighted label entropy across KMeans clusters using Window.partitionBy and log2.
"""

from pyspark.sql import functions as fun
from pyspark.sql import Window

cluster_label = pipeline_model.transform(data).select("cluster", "label")
df = cluster_label.groupBy("cluster", "label").count().orderBy("cluster")
w = Window.partitionBy("cluster")
p_col = df["count"] / fun.sum(df["count"]).over(w)
with_p_col = df.withColumn("p_col", p_col)
result = with_p_col.groupBy("cluster").agg(
    -fun.sum(fun.col("p_col") * fun.log2(fun.col("p_col"))).alias("entropy"),
    fun.sum(fun.col("count")).alias("cluster_size"),
)
result = result.withColumn("weightedClusterEntropy", fun.col("entropy") * fun.col("cluster_size"))
weighted_avg = result.agg(fun.sum(fun.col("weightedClusterEntropy"))).collect()[0][0] / data.count()
