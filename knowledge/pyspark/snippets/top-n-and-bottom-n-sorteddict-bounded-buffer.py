"""
Top-N and Bottom-N SortedDict Bounded Buffer

Category: performance
Tags: rdd, top-n, sortedcontainers, SortedDict, mapPartitions
Status: collected

Maintains a bounded SortedDict of size N inside mapPartitions to keep Top-N or Bottom-N items.
"""

from sortedcontainers import SortedDict

sd = SortedDict()
sd[freq] = url
# Keep Top-10 (pop smallest frequency):
if len(sd) > 10:
    sd.popitem(0)
# For Bottom-10, pop largest frequency instead:
# if len(sd) > 10: sd.popitem(-1)
