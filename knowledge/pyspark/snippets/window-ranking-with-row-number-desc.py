"""
Window Ranking with row_number Desc

Category: window-functions
Tags: window, row_number, ranking, desc
Status: collected

Assigns sequential row numbers within partitions ordered descending.
"""

from pyspark.sql.window import Window
import pyspark.sql.functions as F

temp_per_month_desc = Window.partitionBy("mo").orderBy(F.col("count_temp").desc())
gsod_light.withColumn(
    "row_number", F.row_number().over(temp_per_month_desc)
).show()
