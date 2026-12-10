"""
Delta Lake Offline Feature Store Table

Category: delta-lake
Tags: delta-lake, feature-store, mllib
Status: collected

Persists engineered ML features into a managed Delta Lake database table.
"""

spark.sql("CREATE DATABASE IF NOT EXISTS feature_store")
(
    result_df.write.format("delta")
    .mode("append")
    .option("location", "/FileStore/shared_uploads/delta/retail_features.delta")
    .saveAsTable("feature_store.retail_features")
)
