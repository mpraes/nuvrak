"""
Aggregate Flight Delays with Broadcast and reduceByKey

Category: aggregations
Tags: rdd, broadcast, reduceByKey, itemgetter
Status: collected

Maps flight records to airline names via broadcast lookup, sums delays, and sorts on the driver.
"""

from operator import add, itemgetter

flights = sc.textFile("ontime/flights.csv").map(split).map(parse)
delays = flights.map(lambda f: (airline_lookup.value[f.airline], add(f.dep_delay, f.arv_delay)))
delays = delays.reduceByKey(add).collect()
delays = sorted(delays, key=itemgetter(1))
