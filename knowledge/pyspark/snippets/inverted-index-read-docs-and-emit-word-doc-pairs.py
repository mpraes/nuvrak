"""
Inverted Index Read Docs and Emit Word-Doc Pairs

Category: transformations
Tags: rdd, inverted-index, wholeTextFiles, flatMap
Status: collected

Reads a directory of documents with wholeTextFiles and emits (word, document) pairs.
"""

rdd = spark.sparkContext.wholeTextFiles("/tmp/documents/")

def create_pairs(tuple2):
    document = tuple2[0]
    records = tuple2[1].splitlines()
    pairs = []
    for rec in records:
        for word in rec.split(" "):
            pairs.append((word, document))
    return pairs

word_doc_pairs = rdd.flatMap(create_pairs)
