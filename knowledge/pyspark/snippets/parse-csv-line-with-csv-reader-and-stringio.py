"""
Parse CSV Line with csv.reader and StringIO

Category: transformations
Tags: rdd, csv, parsing, stringio
Status: collected

Closure function that safely splits a CSV line handling delimiters and escaping via csv.reader.
"""

import csv
from io import StringIO

def split(line):
    reader = csv.reader(StringIO(line))
    return next(reader)
