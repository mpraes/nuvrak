"""
Train LDA Topic Model and Log Perplexity

Category: aggregations
Tags: lda, nlp, topic-modeling, perplexity, mllib
Status: collected

Fits a Latent Dirichlet Allocation (LDA) model on TF-IDF features and evaluates upper bound on log perplexity.
"""

from pyspark.ml.clustering import LDA

num_topics = 5
max_iter = 50
lda = LDA(k=num_topics, maxIter=max_iter)
model = lda.fit(vectorized_df)
lp = model.logPerplexity(vectorized_df)
print("The upper bound on perplexity: " + str(lp))
