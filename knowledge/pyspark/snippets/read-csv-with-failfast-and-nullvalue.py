"""
Read CSV with FAILFAST and nullValue

Category: dataframe
Tags: csv, failfast, nullValue, schema
Status: collected

Reads a CSV enforcing a schema in FAILFAST mode and converting empty strings to nulls.
"""

df = (
    spark.read.format("csv")
    .option("header", "true")
    .schema(schema)
    .option("mode", "FAILFAST")
    .option("nullValue", "")
    .load(file)
)
