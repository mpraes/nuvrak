"""
DecisionTreeClassifier with VectorIndexer

Category: transformations
Tags: mllib, VectorIndexer, DecisionTreeClassifier, classification
Status: collected

Assembles features and uses VectorIndexer(maxCategories=40) before fitting a DecisionTreeClassifier.
"""

from pyspark.ml.feature import VectorAssembler, VectorIndexer
from pyspark.ml.classification import DecisionTreeClassifier

cols = unenc_train_data.columns
inputCols = [c for c in cols if c != "Cover_Type"]
assembler = VectorAssembler().setInputCols(inputCols).setOutputCol("featureVector")
indexer = VectorIndexer().setMaxCategories(40).setInputCol("featureVector").setOutputCol("indexedVector")
classifier = DecisionTreeClassifier().setLabelCol("Cover_Type").setFeaturesCol("indexedVector").setPredictionCol("prediction")
