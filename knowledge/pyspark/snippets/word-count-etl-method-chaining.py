"""
Word Count ETL Method Chaining

Category: transformations
Tags: chaining, split, explode, regexp_extract
Status: collected

Reads multiple text files, tokenizes, cleans punctuation, and counts word frequencies using method chaining.
"""

import pyspark.sql.functions as F

results = (
    spark.read.text("./data/gutenberg_books/*.txt")
    .select(F.split(F.col("value"), " ").alias("line"))
    .select(F.explode(F.col("line")).alias("word"))
    .select(F.lower(F.col("word")).alias("word"))
    .select(F.regexp_extract(F.col("word"), "[a-z']+", 0).alias("word"))
    .where(F.col("word") != "")
    .groupby("word")
    .count()
)
