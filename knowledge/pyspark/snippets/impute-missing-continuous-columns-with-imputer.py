"""
Impute Missing Continuous Columns with Imputer

Category: transformations
Tags: mllib, imputer, nulls, preprocessing
Status: collected

Fits and applies PySpark MLlib Imputer estimator to fill nulls with the column mean.
"""

from pyspark.ml.feature import Imputer

imputer = Imputer(
    strategy="mean",
    inputCols=["calories", "protein", "fat", "sodium"],
    outputCols=["calories_i", "protein_i", "fat_i", "sodium_i"],
)
food_imputed = imputer.fit(food).transform(food)
