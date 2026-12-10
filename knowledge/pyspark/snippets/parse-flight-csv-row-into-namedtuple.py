"""
Parse Flight CSV Row into NamedTuple

Category: transformations
Tags: rdd, namedtuple, datetime, parsing
Status: collected

Parses dates, times, and floats from a CSV row into a memory-efficient Flight namedtuple.
"""

from datetime import datetime
from collections import namedtuple

DATE_FMT = "%Y-%m-%d"
TIME_FMT = "%H%M"
fields = ("date", "airline", "flightnum", "origin", "dest", "dep", "dep_delay", "arv", "arv_delay", "airtime", "distance")
Flight = namedtuple("Flight", fields)

def parse(row):
    row[0] = datetime.strptime(row[0], DATE_FMT).date()
    row[5] = datetime.strptime(row[5], TIME_FMT).time()
    row[6] = float(row[6])
    row[7] = datetime.strptime(row[7], TIME_FMT).time()
    row[8] = float(row[8])
    row[9] = float(row[9])
    row[10] = float(row[10])
    return Flight(*row[:11])
