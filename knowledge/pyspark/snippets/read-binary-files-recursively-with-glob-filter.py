"""
Read Binary Files Recursively with Glob Filter

Category: dataframe
Tags: binaryFile, images, glob, read
Status: collected

Loads binary files matching a glob pattern recursively into a DataFrame.
"""

binary_files_df = (
    spark.read.format("binaryFile")
    .option("pathGlobFilter", "*.jpg")
    .option("recursiveFileLookup", "true")
    .load(path)
)
