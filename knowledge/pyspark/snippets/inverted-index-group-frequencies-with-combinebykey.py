"""
Inverted Index Group Frequencies with combineByKey

Category: aggregations
Tags: rdd, inverted-index, combineByKey, search
Status: collected

Remaps ((word, path), freq) to (word, (path, freq)) and aggregates document lists via combineByKey.
"""

mapped = frequencies.map(lambda v: (v[0][0], (v[0][1], v[1])))
inverted_index = mapped.combineByKey(
    lambda a: [a],
    lambda a, b: a.append(b) or a,
    lambda a, b: a.extend(b) or a,
)
inverted_index.saveAsTextFile("/tmp/output/")
