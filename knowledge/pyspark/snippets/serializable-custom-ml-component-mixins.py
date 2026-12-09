"""
Serializable Custom ML Component Mixins

Category: transformations
Tags: mllib, serialization, mixins, DefaultParamsWritable
Status: collected

Adds DefaultParamsReadable and DefaultParamsWritable mixins so custom ML stages can be saved.
"""

from pyspark.ml.util import DefaultParamsReadable, DefaultParamsWritable

class SerializableTransformer(Transformer, HasInputCol, HasOutputCol, DefaultParamsReadable, DefaultParamsWritable):
    pass
