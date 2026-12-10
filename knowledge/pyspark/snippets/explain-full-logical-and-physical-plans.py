"""
Explain Full Logical and Physical Plans

Category: performance
Tags: learning-spark, explain, catalyst, query-plan
Status: collected

Prints Parsed, Analyzed, Optimized Logical, and Physical execution plans for a DataFrame.
"""

count_mnm_df.explain(True)
