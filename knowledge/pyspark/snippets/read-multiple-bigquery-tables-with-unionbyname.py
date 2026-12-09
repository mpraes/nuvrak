"""
Read Multiple BigQuery Tables with unionByName

Category: dataframe
Tags: bigquery, unionByName, reduce
Status: collected

Reads yearly BigQuery tables and unions them while allowing missing columns.
"""

from functools import reduce

def read_df_from_bq(year):
    return spark.read.format("bigquery").option("table", f"bigquery-public-data.noaa_gsod.gsod{year}").load()

gsod = reduce(
    lambda x, y: x.unionByName(y, allowMissingColumns=True),
    [read_df_from_bq(year) for year in range(2010, 2021)],
)
