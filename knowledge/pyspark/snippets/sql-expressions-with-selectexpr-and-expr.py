"""
SQL Expressions with selectExpr and expr

Category: transformations
Tags: selectExpr, expr, where, sql
Status: collected

Blends SQL-style expressions directly inside selectExpr, where, and agg methods.
"""

full_data = full_data.selectExpr(
    "model", "capacity_bytes / pow(1024, 3) capacity_GB", "date", "failure"
)
failures = (
    full_data.where("failure = 1")
    .groupby("model", "capacity_GB")
    .agg(F.expr("count(*) failures"))
)
