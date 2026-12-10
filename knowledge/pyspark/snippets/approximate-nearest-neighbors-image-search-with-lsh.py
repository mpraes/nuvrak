"""
Approximate Nearest Neighbors Image Search with LSH

Category: transformations
Tags: lsh, approxNearestNeighbors, similarity, images
Status: collected

Finds the top 5 most similar images to a query embedding vector using a fitted LSH model.
"""

from pyspark.ml.linalg import Vectors

test_vector = Vectors.dense(test_vec)
result = model.approxNearestNeighbors(lsh_df, test_vector, 5)
result.show()
