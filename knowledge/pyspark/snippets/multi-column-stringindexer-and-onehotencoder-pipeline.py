"""
Multi-Column StringIndexer and OneHotEncoder Pipeline

Category: transformations
Tags: mllib, StringIndexer, OneHotEncoder, VectorAssembler, pipeline
Status: collected

Dynamically encodes all string columns and combines them with numeric features for LinearRegression.
"""

from pyspark.ml import Pipeline
from pyspark.ml.feature import OneHotEncoder, StringIndexer, VectorAssembler
from pyspark.ml.regression import LinearRegression

categoricalCols = [field for (field, dataType) in trainDF.dtypes if dataType == "string"]
indexOutputCols = [x + "Index" for x in categoricalCols]
oheOutputCols = [x + "OHE" for x in categoricalCols]

stringIndexer = StringIndexer(inputCols=categoricalCols, outputCols=indexOutputCols, handleInvalid="skip")
oheEncoder = OneHotEncoder(inputCols=indexOutputCols, outputCols=oheOutputCols)
numericCols = [field for (field, dataType) in trainDF.dtypes if (dataType == "double") & (field != "price")]
vecAssembler = VectorAssembler(inputCols=oheOutputCols + numericCols, outputCol="features")
lr = LinearRegression(labelCol="price", featuresCol="features")

pipeline = Pipeline(stages=[stringIndexer, oheEncoder, vecAssembler, lr])
pipelineModel = pipeline.fit(trainDF)
