"""
Save Managed and Unmanaged Spark SQL Tables

Category: dataframe
Tags: saveAsTable, metastore, managed-table
Status: collected

Persists a DataFrame as a managed table or as an unmanaged table with an explicit storage path.
"""

flights_df.write.mode("overwrite").saveAsTable("managed_us_delay_flights_tbl")
flights_df.write.option("path", "/tmp/data/us_flights_delay").saveAsTable("us_delay_flights_tbl")
