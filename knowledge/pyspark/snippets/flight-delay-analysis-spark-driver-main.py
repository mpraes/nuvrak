"""
Flight Delay Analysis Spark Driver Main

Category: performance
Tags: spark-submit, sparkconf, sparkcontext, driver
Status: collected

End-to-end driver main() orchestrating broadcast lookup, RDD transformations, and driver plotting.
"""

from pyspark import SparkConf, SparkContext
from operator import add, itemgetter

APP_NAME = "Flight Delay Analysis"

def main(sc):
    airlines = dict(sc.textFile("ontime/airlines.csv").map(split).collect())
    airline_lookup = sc.broadcast(airlines)
    flights = sc.textFile("ontime/flights.csv").map(split).map(parse)
    delays = flights.map(lambda f: (airline_lookup.value[f.airline], add(f.dep_delay, f.arv_delay)))
    delays = delays.reduceByKey(add).collect()
    delays = sorted(delays, key=itemgetter(1))
    for d in delays:
        print(f"{d[1]:.0f} minutes delayed\t{d[0]}")
    plot(delays)

if __name__ == "__main__":
    conf = SparkConf().setMaster("local[*]").setAppName(APP_NAME)
    sc = SparkContext(conf=conf)
    main(sc)
