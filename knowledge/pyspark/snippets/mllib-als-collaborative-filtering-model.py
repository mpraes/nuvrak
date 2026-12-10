"""
MLlib ALS Collaborative Filtering Model

Category: transformations
Tags: mllib, als, recommender, implicit-prefs
Status: collected

Trains an Alternating Least Squares (ALS) recommender model with implicit feedback.
"""

from pyspark.ml.recommendation import ALS

model = ALS(
    rank=10, seed=0, maxIter=5, regParam=0.1,
    implicitPrefs=True, alpha=1.0,
    userCol="user", itemCol="artist", ratingCol="count",
).fit(train_data)
