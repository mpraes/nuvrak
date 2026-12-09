"""
Batch Lowercase Columns with toDF

Category: transformations
Tags: columns, rename, toDF, lowercase
Status: collected

Renames all DataFrame columns to lowercase in a single line using toDF.
"""

df_lower = logs.toDF(*[x.lower() for x in logs.columns])
