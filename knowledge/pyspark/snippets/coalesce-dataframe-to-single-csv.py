"""
Coalesce DataFrame to Single CSV

Category: dataframe
Tags: write, csv, coalesce, partitions
Status: collected

Reduces output to a single partition before writing a DataFrame to CSV.
"""

results.coalesce(1).write.csv("./data/simple_count_single_partition.csv")
