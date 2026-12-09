"""
Debug Pandas UDF Locally with .func()

Category: performance
Tags: pandas-udf, debugging, toPandas
Status: collected

Tests a Pandas UDF locally on a small pandas DataFrame sample using the .func attribute.
"""

gsod_local = gsod.where("year = '2018' and mo = '08' and stn = '710920'").toPandas()
print(rate_of_change_temperature.func(gsod_local["da"], gsod_local["temp_norm"]))
