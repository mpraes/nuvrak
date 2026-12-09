"""
Save and Load PipelineModel

Category: transformations
Tags: mllib, pipeline, serialization, save
Status: collected

Persists a fitted PipelineModel to disk and loads it back for inference.
"""

from pyspark.ml.pipeline import PipelineModel

pipeline_food_model.write().overwrite().save("am_I_a_dessert_the_model")
loaded_model = PipelineModel.load("am_I_a_dessert_the_model")
