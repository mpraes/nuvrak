"""
Split Wide DataFrame Columns for Show

Category: dataframe
Tags: numpy, select, columns, inspection
Status: collected

Splits a wide DataFrame's columns into smaller chunks to display cleanly with show().
"""

import numpy as np

column_split = np.array_split(np.array(logs.columns), len(logs.columns) // 3)
for x in column_split:
    logs.select(*x).show(5, False)
