"""
Set Spark Log Level

Category: performance
Tags: logging, sparkcontext, repl
Status: collected

Reduces verbose INFO log output in the Spark shell or batch jobs.
"""

spark.sparkContext.setLogLevel("WARN")
