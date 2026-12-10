"""
Read JSON Create Temp View and Query SQL

Category: dataframe
Tags: learning-spark, json, s3, spark-sql, temp-view
Status: collected

Loads a JSON file into a temporary view and runs a filtered Spark SQL aggregation.
"""

spark.read.json("s3://apache_spark/data/committers.json").createOrReplaceTempView("committers")
results = spark.sql("""
    SELECT name, org, module, release, num_commits
    FROM committers
    WHERE module = 'mllib' AND num_commits > 10
    ORDER BY num_commits DESC
""")
