"""
Window Range Between Unix Timestamps

Category: window-functions
Tags: window, rangeBetween, unix_timestamp, time-series
Status: collected

Computes a sliding time window average over numeric Unix timestamps using rangeBetween.
"""

from pyspark.sql.window import Window
import pyspark.sql.functions as F

ONE_MONTH_ISH = 30 * 60 * 60 * 24
one_month_window = (
    Window.partitionBy("year")
    .orderBy("dt_num")
    .rangeBetween(-ONE_MONTH_ISH, ONE_MONTH_ISH)
)
gsod_light_p.withColumn(
    "avg_count", F.avg("count_temp").over(one_month_window)
).show()
