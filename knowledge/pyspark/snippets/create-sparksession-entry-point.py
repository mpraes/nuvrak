"""
Create SparkSession Entry Point

Category: dataframe
Tags: sparksession, setup, basics
Status: collected

Initializes a SparkSession entry point using the builder pattern.
"""

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("MyPySparkApp")
    .getOrCreate()
)
