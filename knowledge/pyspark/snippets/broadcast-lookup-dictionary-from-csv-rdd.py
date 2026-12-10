"""
Broadcast Lookup Dictionary from CSV RDD

Category: joins
Tags: rdd, broadcast, lookup, collect
Status: collected

Collects a small CSV lookup table into a Python dict and broadcasts it to all cluster nodes.
"""

airlines = dict(sc.textFile("ontime/airlines.csv").map(split).collect())
airline_lookup = sc.broadcast(airlines)
