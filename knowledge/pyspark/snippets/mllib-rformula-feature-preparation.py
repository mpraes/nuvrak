"""
MLlib RFormula Feature Preparation

Category: transformations
Tags: learning-spark, mllib, rformula, feature-engineering
Status: collected

Uses RFormula to automatically index, one-hot encode, and assemble all columns into a feature vector.
"""

from pyspark.ml.feature import RFormula

rFormula = RFormula(
    formula="price ~ .",
    featuresCol="features",
    labelCol="price",
    handleInvalid="skip",
)
