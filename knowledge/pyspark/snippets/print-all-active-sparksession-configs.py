"""
Print All Active SparkSession Configs

Category: performance
Tags: learning-spark, config, sparksession, debugging
Status: collected

Retrieves and prints all runtime configuration key-value pairs from SparkSession.conf.
"""

mconf = spark.conf.getAll
for k, v in mconf.items():
    print(f"{k} -> {v}")
