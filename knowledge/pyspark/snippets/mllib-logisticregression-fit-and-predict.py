"""
MLlib LogisticRegression Fit and Predict

Category: transformations
Tags: learning-spark, mllib, logistic-regression, fit, transform
Status: collected

Trains a regularized LogisticRegression classifier and scores a test DataFrame.
"""

from pyspark.ml.classification import LogisticRegression

lr = LogisticRegression(maxIter=10, regParam=0.3, elasticNetParam=0.8)
lrModel = lr.fit(training)
predictions = lrModel.transform(test)
