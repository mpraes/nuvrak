"""
Filter Lines Containing Substring

Category: transformations
Tags: learning-spark, filter, contains, count, text
Status: collected

Reads a text file, filters rows containing a substring, and triggers execution with count().
"""

strings = spark.read.text("../README.md")
filtered = strings.filter(strings.value.contains("Spark"))
print(filtered.count())
