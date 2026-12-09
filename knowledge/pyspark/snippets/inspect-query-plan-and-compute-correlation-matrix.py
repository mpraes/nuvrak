"""
Inspect Query Plan and Compute Correlation Matrix

Category: performance
Tags: explain, query-plan, mllib, correlation
Status: collected

Prints the formatted physical plan and builds a correlation matrix with VectorAssembler.
"""

from pyspark.ml.feature import VectorAssembler
from pyspark.ml.stat import Correlation
import pandas as pd

results.explain("formatted")
vec = VectorAssembler(inputCols=CONTINUOUS_COLUMNS, outputCol="continuous_features").transform(df)
correlation = Correlation.corr(vec, "continuous_features")
corr_pd = pd.DataFrame(correlation.head().toArray(), index=CONTINUOUS_COLUMNS, columns=CONTINUOUS_COLUMNS)
