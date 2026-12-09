"""
SparkSession Custom Memory and Eager Eval

Category: performance
Tags: sparksession, memory, eager-eval, config
Status: collected

Configures local cores, driver memory, and eager evaluation for REPL exploration.
"""

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("CustomConfigApp")
    .master("local")
    .config("spark.driver.memory", "16g")
    .config("spark.sql.repl.eagerEval.enabled", "True")
    .getOrCreate()
)
