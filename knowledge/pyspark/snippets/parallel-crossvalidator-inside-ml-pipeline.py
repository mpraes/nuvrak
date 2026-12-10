"""
Parallel CrossValidator Inside ML Pipeline

Category: performance
Tags: mllib, CrossValidator, parallelism, pipeline
Status: collected

Places CrossValidator inside the Pipeline with parallelism=4 to avoid re-fitting preprocessing stages.
"""

from pyspark.ml import Pipeline
from pyspark.ml.tuning import CrossValidator

cv = CrossValidator(
    estimator=rf,
    evaluator=evaluator,
    estimatorParamMaps=paramGrid,
    numFolds=3,
    parallelism=4,
    seed=42,
)
pipeline = Pipeline(stages=[stringIndexer, vecAssembler, cv])
pipelineModel = pipeline.fit(trainDF)
