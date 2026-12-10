"""
Filter Large RDD with Broadcasted Bloom Filter

Category: joins
Tags: rdd, bloom-filter, filter, map-side-join
Status: collected

Filters a large pair RDD against a broadcasted Bloom filter to eliminate unneeded records without a shuffle.
"""

def bloom_filter_function(e):
    the_bloom_filter = broadcasted_bloom_filter.value
    key = e[0]
    return key in the_bloom_filter

joined = R.filter(bloom_filter_function)
