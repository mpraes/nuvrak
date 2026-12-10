"""
Extract Distinct Years from Timestamp Column

Category: transformations
Tags: learning-spark, year, distinct, orderBy, dates
Status: collected

Extracts the year from a timestamp column, deduplicates, and sorts chronologically.
"""

from pyspark.sql.functions import year

fire_ts_df.select(year("IncidentDate")).distinct().orderBy(year("IncidentDate")).show()
