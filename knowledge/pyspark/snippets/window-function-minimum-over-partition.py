"""
Window Function Minimum Over Partition

Category: window-functions
Tags: window, partitionBy, min, over
Status: collected

Finds the minimum value per partition without collapsing rows using Window.partitionBy.
"""

from pyspark.sql.window import Window
import pyspark.sql.functions as F

each_year = Window.partitionBy("year")
(
    gsod.withColumn("min_temp", F.min("temp").over(each_year))
    .where("temp = min_temp")
    .orderBy("year", "mo", "da")
    .show()
)
