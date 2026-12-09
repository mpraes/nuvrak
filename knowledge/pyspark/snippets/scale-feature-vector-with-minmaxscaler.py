"""
Scale Feature Vector with MinMaxScaler

Category: transformations
Tags: mllib, scaler, MinMaxScaler, preprocessing
Status: collected

Scales a Vector feature column to the range using MinMaxScaler.
"""

from pyspark.ml.feature import MinMaxScaler

continuous_scaler = MinMaxScaler(
    inputCol="continuous",
    outputCol="continuous_scaled",
)
scaled_df = continuous_scaler.fit(df).transform(df)
