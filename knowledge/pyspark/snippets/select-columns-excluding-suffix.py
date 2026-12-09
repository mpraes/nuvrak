"""
Select Columns Excluding Suffix

Category: dataframe
Tags: columns, list-comprehension, select
Status: collected

Selects all columns except those ending with a specific suffix using list comprehension.
"""

logs_clean = logs.select(*[x for x in logs.columns if not x.endswith("ID")])
