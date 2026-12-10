"""
Fit BucketedRandomProjectionLSH on Image Vectors

Category: transformations
Tags: lsh, BucketedRandomProjectionLSH, hashing, images
Status: collected

Fits a BucketedRandomProjectionLSH model with 200 hash tables and transforms image vectors into hash buckets.
"""

from pyspark.ml.feature import BucketedRandomProjectionLSH

brp = BucketedRandomProjectionLSH(
    inputCol="features",
    outputCol="hashes",
    numHashTables=200,
    bucketLength=2.0,
)
model = brp.fit(output)
lsh_df = model.transform(output)
