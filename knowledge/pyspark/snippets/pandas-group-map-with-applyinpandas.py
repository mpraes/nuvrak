"""
Pandas Group Map with applyInPandas

Category: transformations
Tags: pandas-udf, applyInPandas, split-apply-combine
Status: collected

Applies a pandas DataFrame transformation to each grouped partition using split-apply-combine.
"""

gsod_map = gsod.groupby("stn", "year", "mo").applyInPandas(
    scale_temperature,
    schema="stn string, year string, mo string, da string, temp double, temp_norm double",
)
