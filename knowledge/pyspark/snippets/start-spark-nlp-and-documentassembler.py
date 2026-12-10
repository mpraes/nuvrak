"""
Start Spark NLP and DocumentAssembler

Category: dataframe
Tags: spark-nlp, DocumentAssembler, nlp, setup
Status: collected

Starts a Spark NLP session and converts a raw text column into Spark NLP document annotations.
"""

import sparknlp
from sparknlp.base import DocumentAssembler

spark = sparknlp.start()
document_assembler = (
    DocumentAssembler()
    .setInputCol("content")
    .setOutputCol("document")
    .setCleanupMode("shrink")
)
