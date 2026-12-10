"""
Compare Simple and Formatted Physical Explain Plans

Category: performance
Tags: explain, physical-plan, debugging, spark3
Status: collected

Prints Spark 3 simple and formatted query execution plans for a filtered DataFrame.
"""

filtered = strings.filter(strings.value.contains("Spark"))
filtered.explain(mode="simple")
filtered.explain(mode="formatted")
