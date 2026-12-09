"""
Build ML Pipeline with LogisticRegression

Category: transformations
Tags: mllib, pipeline, LogisticRegression, classification
Status: collected

Assembles Imputer, VectorAssembler, MinMaxScaler, and LogisticRegression into a Pipeline.
"""

from pyspark.ml import Pipeline
import pyspark.ml.feature as MF
from pyspark.ml.classification import LogisticRegression

lr = LogisticRegression(featuresCol="features", labelCol="dessert", predictionCol="prediction")
food_pipeline = Pipeline(
    stages=[imputer, continuous_assembler, continuous_scaler, preml_assembler, lr]
)
