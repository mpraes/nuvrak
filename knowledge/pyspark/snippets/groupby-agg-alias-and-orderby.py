"""
GroupBy Agg Alias and OrderBy

Category: aggregations
Tags: learning-spark, groupby, agg, alias, orderBy
Status: collected

Groups by State and Color, computes total sum with alias, and sorts descending.
"""

from pyspark.sql.functions import sum

count_mnm_df = (
    mnm_df.select("State", "Color", "Count")
    .groupBy("State", "Color")
    .agg(sum("Count").alias("Total"))
    .orderBy("Total", ascending=False)
)
