"""
Drop Columns Matching Pattern

Category: transformations
Tags: drop, columns, list-comprehension
Status: collected

Drops all columns whose name contains a specific substring using list comprehension unpacking.
"""

df = df.drop(*[col for col in df.columns if "ID" in col])
