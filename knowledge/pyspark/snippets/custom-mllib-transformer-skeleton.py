"""
Custom MLlib Transformer Skeleton

Category: transformations
Tags: mllib, transformer, custom, params
Status: collected

Creates a custom PySpark ML Transformer using HasInputCol, HasOutputCol, Param, and _transform().
"""

from pyspark import keyword_only
from pyspark.ml import Transformer
from pyspark.ml.param import Param, Params, TypeConverters
from pyspark.ml.param.shared import HasInputCol, HasOutputCol

class ScalarNAFiller(Transformer, HasInputCol, HasOutputCol):
    filler = Param(Params._dummy(), "filler", "Replacement value for nulls.", typeConverter=TypeConverters.toFloat)

    @keyword_only
    def __init__(self, inputCol=None, outputCol=None, filler=None):
        super().__init__()
        self._setDefault(filler=None)
        self.setParams(**self._input_kwargs)

    @keyword_only
    def setParams(self, inputCol=None, outputCol=None, filler=None):
        return self._set(**self._input_kwargs)

    def getFiller(self):
        return self.getOrDefault(self.filler)

    def _transform(self, dataset):
        return dataset.withColumn(self.getOutputCol(), dataset[self.getInputCol()].cast("double")).fillna(self.getFiller(), self.getOutputCol())
