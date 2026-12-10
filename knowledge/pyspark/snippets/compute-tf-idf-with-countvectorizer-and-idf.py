"""
Compute TF-IDF with CountVectorizer and IDF

Category: transformations
Tags: nlp, tf-idf, CountVectorizer, IDF, mllib
Status: collected

Computes term frequencies with CountVectorizer and scales them using inverse document frequency (IDF).
"""

from pyspark.ml.feature import CountVectorizer, IDF
from pyspark.sql import functions as fun

cv = CountVectorizer(inputCol="tokens", outputCol="raw_features")
cv_model = cv.fit(tokens_df)
vectorized_tokens = cv_model.transform(tokens_df)

idf = IDF(inputCol="raw_features", outputCol="features")
idf_model = idf.fit(vectorized_tokens)
vectorized_df = idf_model.transform(vectorized_tokens).drop(fun.col("raw_features"))
