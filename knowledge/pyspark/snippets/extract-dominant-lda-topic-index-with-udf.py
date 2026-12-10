"""
Extract Dominant LDA Topic Index with UDF

Category: transformations
Tags: lda, nlp, udf, topicDistribution
Status: collected

Transforms documents with a trained LDA model and extracts the highest-probability topic index per row.
"""

from pyspark.sql import functions as fun
from pyspark.sql.types import IntegerType

lda_df = model.transform(vectorized_df)
max_index = fun.udf(lambda x: x.tolist().index(max(x)) + 1, IntegerType())
lda_df = lda_df.withColumn("topic_index", max_index(fun.col("topicDistribution")))
lda_df.select("title", "topic_index").show(10, truncate=False)
