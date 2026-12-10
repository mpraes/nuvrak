"""
MLlib LDA Topic Modeling

Category: transformations
Tags: mllib, lda, nlp, clustering
Status: collected

Fits a Latent Dirichlet Allocation (LDA) model on feature vectors to extract topics.
"""

from pyspark.ml.clustering import LDA

train_df = spark.read.table("retail_features").selectExpr("selected_features as features")
lda = LDA(k=3, maxIter=1)
lda_model = lda.fit(train_df)
lda_model.describeTopics(3).show()
