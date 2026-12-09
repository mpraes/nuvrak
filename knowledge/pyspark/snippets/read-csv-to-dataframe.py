"""
Read CSV to DataFrame

Category: dataframe
Tags: csv, io, spark-sql
Status: collected

Loads a CSV file as a DataFrame.
"""

df = spark.read.csv("file.csv")
