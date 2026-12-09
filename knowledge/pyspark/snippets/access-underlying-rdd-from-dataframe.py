"""
Access Underlying RDD from DataFrame

Category: dataframe
Tags: rdd, dataframe, collect
Status: collected

Accesses the underlying RDD[Row] of a DataFrame via the rdd attribute.
"""

rdd_rows = df.rdd
print(rdd_rows.collect())
