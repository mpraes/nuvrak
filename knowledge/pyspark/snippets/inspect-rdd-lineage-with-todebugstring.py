"""
Inspect RDD Lineage with toDebugString

Category: performance
Tags: rdd, lineage, debugging, toDebugString
Status: collected

Prints the RDD execution lineage and partition dependencies before triggering an action.
"""

print(wc.toDebugString())
