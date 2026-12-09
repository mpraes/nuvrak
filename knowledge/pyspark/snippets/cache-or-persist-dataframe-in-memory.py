"""
Cache or Persist DataFrame in Memory

Category: performance
Tags: cache, persist, memory, optimization
Status: collected

Caches a DataFrame with default MEMORY_AND_DISK or explicit storage level.
"""

df.cache()
# Or with explicit storage level:
from pyspark import StorageLevel
df.persist(StorageLevel.MEMORY_ONLY)
