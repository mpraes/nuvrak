"""
Assemble Image Embeddings Vector for LSH

Category: dataframe
Tags: lsh, embeddings, VectorAssembler, images
Status: collected

Loads image embedding vectors from CSV and combines feature columns into a single vector column.
"""

from pyspark.ml.feature import VectorAssembler

input_df = spark.read.option("inferSchema", True).csv(data_directory + "/input_data_vectors.csv")
vector_columns = input_df.columns[1:]
assembler = VectorAssembler(inputCols=vector_columns, outputCol="features")
output = assembler.transform(input_df).select("_c0", "features")
