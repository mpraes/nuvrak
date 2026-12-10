"""
MnM Count GroupBy and Filter

Category: aggregations
Tags: learning-spark, groupby, sum, orderBy, where
Status: collected

Reads a CSV file, aggregates counts by State and Color, and filters results for California.
"""

mnm_df = spark.read.format("csv").option("header", "true").option("inferSchema", "true").load(mnm_file)
count_mnm_df = mnm_df.select("State", "Color", "Count").groupBy("State", "Color").sum("Count").orderBy("sum(Count)", ascending=False)
ca_count_mnm_df = mnm_df.select("State", "Color", "Count").where(mnm_df.State == "CA").groupBy("State", "Color").sum("Count").orderBy("sum(Count)", ascending=False)
