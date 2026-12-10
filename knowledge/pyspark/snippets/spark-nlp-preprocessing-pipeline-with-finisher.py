"""
Spark NLP Preprocessing Pipeline with Finisher

Category: transformations
Tags: spark-nlp, pipeline, Finisher, stemmer, stopwords
Status: collected

Chains Spark NLP annotators and Finisher to output clean stemmed token arrays in a PySpark DataFrame.
"""

from pyspark.ml import Pipeline
from sparknlp.base import Finisher

finisher = (
    Finisher()
    .setInputCols(["stem"])
    .setOutputCols(["tokens"])
    .setOutputAsArray(True)
    .setCleanAnnotations(False)
)
nlp_pipeline = Pipeline(
    stages=[document_assembler, tokenizer, normalizer, stopwords_cleaner, stemmer, finisher]
)
nlp_model = nlp_pipeline.fit(df)
tokens_df = nlp_model.transform(df).select("title", "tokens")
