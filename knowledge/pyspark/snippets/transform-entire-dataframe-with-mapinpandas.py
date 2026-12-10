"""
Transform Entire DataFrame with mapInPandas

Category: performance
Tags: pandas-udf, mapInPandas, iterator
Status: collected

Applies a generator function over batches of pandas DataFrames across partitions.
"""

def pandas_filter(iterator):
    for pdf in iterator:
        yield pdf[pdf.id == 1]

df.mapInPandas(pandas_filter, schema=df.schema).show()
