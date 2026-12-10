"""
RDD Word Count with operator.add

Category: aggregations
Tags: rdd, wordcount, flatMap, reduceByKey, add
Status: collected

Splits text into tokens, maps each word to 1, sums counts with operator.add, and saves to disk.
"""

from operator import add

def tokenize(text):
    return text.split()

text = sc.textFile("shakespeare.txt")
words = text.flatMap(tokenize)
wc = words.map(lambda x: (x, 1))
counts = wc.reduceByKey(add)
counts.saveAsTextFile("wc")
